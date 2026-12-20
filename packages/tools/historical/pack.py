#!/usr/bin/env python3
"""Build, fetch and verify the data archive of a historical pack.

Pack data is not committed. The repository keeps `packs/<pack>/PACK.md` and `packs/<pack>/pack.lock.json`; the data
ships as a release asset, `<pack>-<version>.tar.xz`, on the GitHub release `pack-<pack>-v<version>`.

    python3 -I packages/tools/historical/pack.py fetch  [--pack ID]          download, check sha256, extract into packs/<pack>/
    python3 -I packages/tools/historical/pack.py verify [--pack ID]          compare packs/<pack>/ with the lock (exit 1 if not)
    python3 -I packages/tools/historical/pack.py build  [--pack ID] --version X [--out DIR]
                                                                    write the archive and a new lock from packs/<pack>/

The archive is reproducible: entries sorted by path, mtime 0, owner 0, modes 0644/0755, xz preset 9e. The content
digest is sha256 over the sorted lines "<path>\\t<sha256 of file>\\n" of every data file; PACK.md and the lock are not
data and are excluded. `fetch` uses a cached archive under packs/.cache/ when its sha256 matches.
"""
import argparse
import hashlib
import io
import json
import lzma
import os
import pathlib
import shutil
import sys
import tarfile
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[3]
REPO = "Snapfzz/hrlwm"
NOT_DATA = {"PACK.md", "pack.lock.json", ".gitignore"}


def data_files(d):
    out = []
    for p in sorted(d.rglob("*")):
        rel = p.relative_to(d).as_posix()
        if p.is_file() and rel not in NOT_DATA and "__pycache__" not in rel and not rel.startswith(".cache/"):
            out.append(rel)
    return out


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def content_digest(d, files):
    h = hashlib.sha256()
    for rel in files:
        h.update(f"{rel}\t{sha256_file(d / rel)}\n".encode())
    return h.hexdigest()


def lock_path(pack):
    return ROOT / "packs" / pack / "pack.lock.json"


def read_lock(pack):
    p = lock_path(pack)
    if not p.is_file():
        raise SystemExit(f"[STOP] {p} not found")
    return json.loads(p.read_text(encoding="utf-8"))


def build(pack, version, out):
    d = ROOT / "packs" / pack
    files = data_files(d)
    if not files:
        raise SystemExit(f"[STOP] no data under {d}; run fetch first or add the data")
    name = f"{pack}-{version}.tar.xz"
    out.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.PAX_FORMAT) as tar:
        for rel in files:
            p = d / rel
            ti = tarfile.TarInfo(rel)
            ti.size = p.stat().st_size
            ti.mtime = 0
            ti.uid = ti.gid = 0
            ti.uname = ti.gname = ""
            ti.mode = 0o755 if os.access(p, os.X_OK) else 0o644
            with open(p, "rb") as f:
                tar.addfile(ti, f)
    data = lzma.compress(buf.getvalue(), format=lzma.FORMAT_XZ, preset=9 | lzma.PRESET_EXTREME)
    (out / name).write_bytes(data)
    tag = f"pack-{pack}-v{version}"
    lock = {
        "pack": pack,
        "version": version,
        "release": tag,
        "archive": name,
        "url": f"https://github.com/{REPO}/releases/download/{tag}/{name}",
        "archive_sha256": hashlib.sha256(data).hexdigest(),
        "archive_bytes": len(data),
        "content_sha256": content_digest(d, files),
        "files": len(files),
        "bytes": sum((d / r).stat().st_size for r in files),
    }
    lock_path(pack).write_text(json.dumps(lock, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {out / name} ({len(data):,} bytes, {len(files)} files, {lock['bytes']:,} bytes unpacked)")
    print(f"wrote {lock_path(pack)}")
    return 0


def verify(pack, quiet=False):
    lock = read_lock(pack)
    d = ROOT / "packs" / pack
    files = data_files(d)
    got = content_digest(d, files) if files else None
    ok = got == lock["content_sha256"] and len(files) == lock["files"]
    if not quiet:
        print(("ok" if ok else "MISMATCH") + f": {pack} {lock['version']}, {len(files)} files"
              + ("" if ok else f" (lock: {lock['files']} files, content {lock['content_sha256'][:12]}; here {str(got)[:12]})"))
    return 0 if ok else 1


def fetch(pack, force=False):
    lock = read_lock(pack)
    d = ROOT / "packs" / pack
    if not force and verify(pack, quiet=True) == 0:
        print(f"ok: {pack} {lock['version']} already present")
        return 0
    cache = ROOT / "packs" / ".cache"
    cache.mkdir(parents=True, exist_ok=True)
    arc = cache / lock["archive"]
    if not (arc.is_file() and sha256_file(arc) == lock["archive_sha256"]):
        print(f"downloading {lock['url']}")
        tmp = arc.with_suffix(".part")
        with urllib.request.urlopen(lock["url"], timeout=300) as r, open(tmp, "wb") as f:
            shutil.copyfileobj(r, f)
        got = sha256_file(tmp)
        if got != lock["archive_sha256"]:
            tmp.unlink()
            raise SystemExit(f"[STOP] sha256 mismatch for {lock['archive']}: got {got}")
        tmp.replace(arc)
    for rel in data_files(d):
        (d / rel).unlink()
    with tarfile.open(arc, mode="r:xz") as tar:
        for m in tar.getmembers():
            if not m.isfile() or m.name.startswith("/") or ".." in pathlib.PurePosixPath(m.name).parts:
                raise SystemExit(f"[STOP] unsafe entry in archive: {m.name}")
        tar.extractall(d, filter="data")
    return verify(pack)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=["build", "fetch", "verify"])
    ap.add_argument("--pack", default="dai-viet-1516-1631")
    ap.add_argument("--version")
    ap.add_argument("--out", default=str(ROOT / "dist" / "packs"))
    ap.add_argument("--force", action="store_true", help="fetch: extract even if the data already matches")
    a = ap.parse_args()
    if a.cmd == "build":
        if not a.version:
            raise SystemExit("[STOP] build needs --version")
        return build(a.pack, a.version, pathlib.Path(a.out))
    if a.cmd == "verify":
        return verify(a.pack)
    return fetch(a.pack, a.force)


if __name__ == "__main__":
    sys.exit(main())
