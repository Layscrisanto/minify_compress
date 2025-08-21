# -*- coding: utf-8 -*-
"""CLI for generic, format-agnostic token compression + optional HTML/CSS/JS minify (NO CTX).
Keeps SAME type on output. Uses sidecar .map.json for S/B/X/K tables.
"""

from __future__ import annotations
import sys
import json
import argparse
import os
from typing import Any, Dict

from .config import DEFAULT_MODEL, DEFAULT_BACKEND
from .io_utils import _read_text_auto, _write_utf8
from . import compress_any, decompress_any, demo_counts, count_tokens

def _read_text(path: str | None) -> str:
    return _read_text_auto(path) if path else sys.stdin.read()

def _read_json(path: str) -> Dict[str, Any]:
    txt = _read_text_auto(path)
    return json.loads(txt)

def _write_json(obj: Any, path: str | None) -> None:
    _write_utf8(json.dumps(obj, ensure_ascii=False, indent=2), path)

def _default_sidecar_path(out_path: str | None, in_path: str | None) -> str:
    base = out_path or in_path or "output"
    return base + ".map.json"

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="form_token_tools",
        description="Generic compression (no CTX): local dict (^S/^B), recode IDs/Dates, KV-keys + optional HTML/CSS/JS minify. SAME type output."
    )
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--compress", action="store_true", help="Compress/minify input; output is same type (text).")
    mode.add_argument("--decompress", action="store_true", help="Decompress using sidecar map.")
    mode.add_argument("--demo", action="store_true", help="Show token counts before/after (no sidecar).")

    p.add_argument("--in", dest="infile", type=str, help="Input file path. Reads STDIN if omitted.")
    p.add_argument("--out", dest="outfile", type=str, help="Output file path. Writes STDOUT if omitted.")

    # tokenization/backend
    p.add_argument("--model", type=str, default=DEFAULT_MODEL, help=f"Model name (default: {DEFAULT_MODEL})")
    p.add_argument("--backend", type=str, default=DEFAULT_BACKEND, choices=["auto","hf","tiktoken","ollama"],
                   help=f"Tokenization backend (default: {DEFAULT_BACKEND})")
    p.add_argument("--hf-name", dest="hf_name", type=str, default=None, help="HF tokenizer name (when backend=hf).")

    # === NEW: minify ===
    p.add_argument("--minify", choices=["auto","html","css","js"], default=None,
                   help="Minify input (auto by extension or explicit type).")
    p.add_argument("--keep-css-licenses", action="store_true",
                   help="Keep /*! ... */ license comments in CSS.")

    # local dict knobs
    p.add_argument("--no-terms", action="store_true", help="Disable local terms (^S).")
    p.add_argument("--term-min-len", type=int, default=12, help="Min length for a term (default: 12).")
    p.add_argument("--term-min-freq", type=int, default=3, help="Min frequency for a term (default: 3).")
    p.add_argument("--term-max", type=int, default=128, help="Max number of terms to keep (default: 128).")

    p.add_argument("--no-blocks", action="store_true", help="Disable paragraph blocks (^B).")
    p.add_argument("--block-min-chars", type=int, default=160, help="Min chars for a block (default: 160).")
    p.add_argument("--block-min-freq", type=int, default=2, help="Min frequency for a block (default: 2).")
    p.add_argument("--block-max", type=int, default=64, help="Max number of blocks to keep (default: 64).")

    # recode knobs
    p.add_argument("--no-recode-ids", action="store_true", help="Disable UUID/HEX recoding.")
    p.add_argument("--no-recode-dates", action="store_true", help="Disable datetime/date recoding.")

    # whitespace normalize
    p.add_argument("--normalize-ws", action="store_true", help="Conservative whitespace normalization.")

    # KV-keys (genérico)
    p.add_argument("--kv-keys", action="store_true", help="Enable generic key shortening (JSON/YAML/INI-like).")
    p.add_argument("--kv-min-len", type=int, default=6, help="Minimum key length to shorten (default: 6).")
    p.add_argument("--kv-min-freq", type=int, default=2, help="Minimum frequency for a key (default: 2).")
    p.add_argument("--kv-max", type=int, default=128, help="Maximum number of keys to shorten (default: 128).")

    # sidecar
    p.add_argument("--sidecar-in", type=str, default=None, help="Existing sidecar map.json to merge/use.")
    p.add_argument("--sidecar-out", type=str, default=None, help="Path to write sidecar map.json (default: <out>.map.json).")

    p.add_argument("--print-stats", action="store_true", help="Print token stats to STDERR.")
    return p

def _resolve_minify_kind(kind: str | None, infile: str | None) -> str | None:
    if not kind:
        return None
    if kind != "auto":
        return kind
    # auto by extension
    if infile:
        ext = os.path.splitext(infile)[1].lower()
        if ext in (".html", ".htm"):
            return "html"
        if ext == ".css":
            return "css"
        if ext == ".js":
            return "js"
    return None

def main() -> None:
    args = build_parser().parse_args()

    if args.demo:
        text = _read_text(args.infile)
        stats = demo_counts(text, model=args.model, backend=args.backend, hf_name=args.hf_name)
        _write_utf8(json.dumps(stats, ensure_ascii=False, indent=2), args.outfile)
        return

    if args.compress:
        src = _read_text(args.infile)
        side_in = None
        if args.sidecar_in:
            try:
                side_in = _read_json(args.sidecar_in)
            except Exception:
                side_in = None

        minify_kind = _resolve_minify_kind(args.minify, args.infile)

        out_text, sidecar = compress_any(
            src,
            model=args.model, backend=args.backend, hf_name=args.hf_name,
            # minify first
            minify=minify_kind, keep_css_licenses=args.keep_css_licenses,
            # generic compressor knobs
            use_terms=not args.no_terms,
            term_min_len=args.term_min_len, term_min_freq=args.term_min_freq, term_max=args.term_max,
            use_blocks=not args.no_blocks,
            block_min_chars=args.block_min_chars, block_min_freq=args.block_min_freq, block_max=args.block_max,
            recode_ids=not args.no_recode_ids,
            recode_dates=not args.no_recode_dates,
            normalize_ws=args.normalize_ws,
            sidecar_in=side_in,
            kv_keys=args.kv_keys, kv_min_len=args.kv_min_len, kv_min_freq=args.kv_min_freq, kv_max=args.kv_max,
        )

        if args.print_stats:
            base_tok = count_tokens(src, model=args.model, backend=args.backend, hf_name=args.hf_name)
            out_tok  = count_tokens(out_text, model=args.model, backend=args.backend, hf_name=args.hf_name)
            sys.stderr.write(json.dumps({
                "base_tokens": base_tok, "final_tokens": out_tok, "gain": base_tok - out_tok
            }, ensure_ascii=False) + "\n")

        _write_utf8(out_text, args.outfile)

        side_path = args.sidecar_out or _default_sidecar_path(args.outfile, args.infile)
        _write_json(sidecar, side_path)
        return

    if args.decompress:
        src = _read_text(args.infile)
        side_path = args.sidecar_in or _default_sidecar_path(args.infile, args.infile)
        try:
            sidecar = _read_json(side_path)
        except Exception:
            sidecar = {"S": [], "B": [], "X": [], "K": []}
        restored = decompress_any(src, sidecar=sidecar)
        _write_utf8(restored, args.outfile)
        return

if __name__ == "__main__":
    main()
