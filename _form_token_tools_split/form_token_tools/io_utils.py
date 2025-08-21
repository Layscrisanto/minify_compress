# -*- coding: utf-8 -*-
"""I/O helpers: read/write text, stable JSON, hashing."""
import sys
import json
import hashlib
from typing import Any

def _read_text_auto(path: str) -> str:
    with open(path, "rb") as f:
        raw = f.read()
    if raw.startswith(b"\xef\xbb\xbf"): return raw.decode("utf-8-sig")
    if raw.startswith(b"\xff\xfe"):     return raw.decode("utf-16-le")
    if raw.startswith(b"\xfe\xff"):     return raw.decode("utf-16-be")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("latin-1")

def _write_utf8(text: str, outfile: str | None) -> None:
    if outfile:
        with open(outfile, "w", encoding="utf-8") as w:
            w.write(text); return
    sys.stdout.reconfigure(encoding="utf-8")
    print(text)

def _stable_json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True)

def _sha12(s: str) -> str:
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:12]

def _hash(val: Any) -> str:
    return hashlib.sha1(_stable_json(val).encode("utf-8")).hexdigest()[:10]
