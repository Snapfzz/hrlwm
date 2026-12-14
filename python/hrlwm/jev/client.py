"""Client with a request/response cache.

Every request is a JSON body. Its key is the sha256 of the body serialised with sorted keys, so the same question gives the
same key on every machine. A 200 response is stored as `<cache>/responses/<key>.json`; every attempt (request body, status,
response or error text, attempt number) is appended to `<cache>/calls.jsonl`. Headers are never logged, so the key cannot
reach the cache. With `live=False` a missing entry is an error, never a network call: that is `replay`.

Live requests go through a `transport(url, body_bytes, headers) -> (status, text, retry_after)`; the default uses urllib. Tests
pass a fake. 429 and 5xx are retried with backoff. A cost cap (estimated input tokens times the configured price) stops
the run before the request that would pass it.
"""
import hashlib
import json
import os
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RETRY = {0, 429, 500, 502, 503, 504}


class CostCapExceeded(RuntimeError):
    pass


class MissingKey(RuntimeError):
    pass


class CacheMiss(RuntimeError):
    pass


def canonical_body(body):
    return json.dumps(body, sort_keys=True, ensure_ascii=False)


def body_key(body):
    return hashlib.sha256(canonical_body(body).encode("utf-8")).hexdigest()


def estimate_tokens(body):
    """A rough count of input tokens: one per four characters of the canonical body."""
    return len(canonical_body(body)) // 4 + 1


def _urllib_transport(url, data, headers):
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return resp.status, resp.read().decode("utf-8"), None
    except urllib.error.HTTPError as e:
        ra = e.headers.get("retry-after") if e.headers else None
        return e.code, e.read().decode("utf-8", "replace")[:2000], int(ra) if ra and ra.isdigit() else None
    except Exception as e:  # transient network error
        return 0, f"{type(e).__name__}", None


class Client:
    def __init__(self, cache_dir, config, live=False, transport=None, sleep=time.sleep):
        self.cache = Path(cache_dir)
        self.resp_dir = self.cache / "responses"
        self.resp_dir.mkdir(parents=True, exist_ok=True)
        self.cfg, self.live, self.transport, self.sleep = config, live, transport or _urllib_transport, sleep
        self.lock = threading.Lock()
        self.mem = {}
        self.bad = set()
        self.hits = self.requests = self.failed = 0
        self.in_tokens = 0
        self.spent = 0.0

    # -- key: read at the moment of a live request, never stored on the object, never logged
    def _headers(self):
        key = ""
        if self.cfg.key_env:
            key = os.environ.get(self.cfg.key_env, "")
        if not key and self.cfg.key_file:
            key = Path(self.cfg.key_file).read_text(encoding="utf-8").strip()
        if not key:
            raise MissingKey("no API key: set the environment variable named by `key_env` or give a `key_file`")
        return {"Authorization": "Bearer " + key, "Content-Type": "application/json", "User-Agent": "hrlwm-reader/1"}

    def lookup(self, key):
        with self.lock:
            if key in self.mem:
                return self.mem[key]
        p = self.resp_dir / f"{key}.json"
        if p.is_file():
            resp = json.loads(p.read_text(encoding="utf-8"))
            with self.lock:
                self.mem[key] = resp
            return resp
        return None

    def _log(self, rec):
        with self.lock, open(self.cache / "calls.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")

    def _charge(self, body):
        cost = estimate_tokens(body) / 1e6 * self.cfg.price_per_mtok_in
        with self.lock:
            if self.spent + cost > self.cfg.cost_cap_usd:
                raise CostCapExceeded(f"the next request would take the estimated spend past the cap of {self.cfg.cost_cap_usd} USD "
                                      f"(spent {self.spent:.4f})")
            self.spent += cost
            self.in_tokens += estimate_tokens(body)

    def _post(self, key, body):
        data = canonical_body(body).encode("utf-8")
        self._charge(body)
        for attempt in range(1, self.cfg.max_tries + 1):
            status, text, retry_after = self.transport(self.cfg.endpoint, data, self._headers())
            parsed = json.loads(text) if status == 200 else None
            self._log({"key": key, "attempt": attempt, "status": status, "request": body,
                       "response": parsed if parsed is not None else text[:500]})
            with self.lock:
                self.requests += 1
            if status == 200:
                tmp = self.resp_dir / f"{key}.tmp"
                tmp.write_text(json.dumps(parsed, ensure_ascii=False, sort_keys=True), encoding="utf-8")
                os.replace(tmp, self.resp_dir / f"{key}.json")
                return parsed
            if status in RETRY:
                self.sleep(min(60, retry_after or 2 ** attempt))
                continue
            break
        with self.lock:
            self.failed += 1
        raise RuntimeError(f"request {key[:12]} failed with status {status}")

    def ask(self, body):
        key = body_key(body)
        cached = self.lookup(key)
        if cached is not None:
            with self.lock:
                self.hits += 1
            return cached
        if key in self.bad:
            raise RuntimeError(f"request {key[:12]} failed earlier in this run")
        if not self.live:
            raise CacheMiss(f"request {key[:12]} is not in the cache and live calls are off")
        try:
            resp = self._post(key, body)
        except (CostCapExceeded, CacheMiss, MissingKey):
            raise
        except RuntimeError:
            self.bad.add(key)
            raise
        with self.lock:
            self.mem[key] = resp
        return resp

    def missing(self, bodies):
        return {body_key(b): b for b in bodies if self.lookup(body_key(b)) is None}

    def prefetch(self, bodies):
        """Fetch every body not yet cached, `max_workers` at a time. Returns the number of live requests made."""
        todo = self.missing(bodies)
        if not todo:
            return 0
        if not self.live:
            raise CacheMiss(f"{len(todo)} requests are not in the cache and live calls are off")
        # the cap is checked up front for the whole batch, so a run does not stop half way through a sentence
        est = sum(estimate_tokens(b) for b in todo.values()) / 1e6 * self.cfg.price_per_mtok_in
        if self.spent + est > self.cfg.cost_cap_usd:
            raise CostCapExceeded(f"{len(todo)} requests would cost an estimated {est:.4f} USD, over the cap of "
                                  f"{self.cfg.cost_cap_usd} USD")
        with ThreadPoolExecutor(max_workers=self.cfg.max_workers) as ex:
            list(ex.map(lambda kv: self._fetch(*kv), todo.items()))
        return len(todo)

    def _fetch(self, key, body):
        try:
            resp = self._post(key, body)
        except RuntimeError as e:
            if isinstance(e, (CostCapExceeded, CacheMiss, MissingKey)):
                raise
            self.bad.add(key)
            return  # logged in calls.jsonl; the reader turns the missing answer into a jev_request_failed gap row
        with self.lock:
            self.mem[key] = resp
