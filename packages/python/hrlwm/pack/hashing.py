"""Canonical hashing shared by gap ids, finding ids, quote hashes and the build manifest.

Everything hashes UTF-8 bytes, lowercase hex. Text is normalised to NFC before it is hashed (`text_sha256`) so that
the same words typed with different Unicode compositions get one id. Nothing here depends on a position in a file or on
the order a model answered in.
"""
import hashlib
import unicodedata
from pathlib import Path

SEP = "|"


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def text_sha256(text):
    """sha256 of the NFC form of `text`."""
    return sha256_bytes(unicodedata.normalize("NFC", text).encode("utf-8"))


def tree_digest(root, files=None):
    """Digest over sorted lines `<relative path>\\t<sha256 of file>\\n`, the same rule as the pack lock's content
    digest. `files` limits the tree to those relative paths (default: every file, sorted, `__pycache__` skipped).
    Returns (digest, number of files)."""
    root = Path(root)
    if files is None:
        files = sorted(p.relative_to(root).as_posix() for p in root.rglob("*")
                       if p.is_file() and "__pycache__" not in p.parts)
    h = hashlib.sha256()
    for rel in files:
        h.update(f"{rel}\t{sha256_file(root / rel)}\n".encode("utf-8"))
    return h.hexdigest(), len(files)


def finding_id(kind, subject_id, anchor_sha, target_id="", reason_code=""):
    """Content-anchored id: sha256 over `kind|subject_id|anchor_sha|target_id|reason_code`. Returns (first 12 hex,
    full 64 hex). `anchor_sha` is the hash of the normalised text the finding rests on, not a line number, so
    re-parsing a source that moves a line does not change the id of a finding about the same words. Fields may not
    contain `|`."""
    parts = (kind, subject_id, anchor_sha, target_id, reason_code)
    for p in parts:
        if SEP in p:
            raise ValueError(f"id field contains {SEP!r}: {p!r}")
    full = sha256_bytes(SEP.join(parts).encode("utf-8"))
    return full[:12], full
