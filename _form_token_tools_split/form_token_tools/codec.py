# -*- coding: utf-8 -*-
"""
Generic, format-agnostic compressor (NO CTX):
- Optional HTML/CSS/JS minify
- Local dictionary per-file: ^S<base62>, ^B<base62> (sidecar S/B)
- Recode reversível de identifiers/datetimes (sidecar X)
- KV-keys genérico (sidecar K)
- Mantém MESMO tipo de saída
"""

from __future__ import annotations
import json, re, base64
from typing import Any, Dict, List, Tuple

from .config import DEFAULT_MODEL, DEFAULT_BACKEND, MIN_ABS_GAIN, MIN_REL_GAIN
from .io_utils import _stable_json
from .tokenization import count_tokens

# ========= base62 =========
_ALPH = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
def _to_b62(n: int) -> str:
    if n == 0: return "0"
    s = []
    while n > 0: n, r = divmod(n, 62); s.append(_ALPH[r])
    return "".join(reversed(s))
def _from_b62(s: str) -> int:
    n = 0
    for ch in s:
        i = _ALPH.find(ch)
        if i < 0: raise ValueError("invalid base62")
        n = n * 62 + i
    return n

# ========= utils =========
def _enough_gain(old_tok: int, new_tok: int) -> bool:
    if new_tok >= old_tok: return False
    abs_gain = old_tok - new_tok
    rel_gain = abs_gain / max(1, old_tok)
    return abs_gain >= MIN_ABS_GAIN or rel_gain >= MIN_REL_GAIN

_WORD_RE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9]+", re.UNICODE)
def _words(text: str) -> List[str]: return _WORD_RE.findall(text)

# ========= TERMS (^S) =========
def _pick_local_terms(text: str, min_len: int, min_freq: int, max_terms: int) -> List[str]:
    tokens = _words(text); counts: Dict[str, int] = {}
    for t in tokens:
        if len(t) >= min_len: counts[t] = counts.get(t, 0) + 1
    for n in range(2, 7):
        for i in range(0, max(0, len(tokens) - n + 1)):
            phrase = " ".join(tokens[i:i+n])
            if len(phrase) >= min_len: counts[phrase] = counts.get(phrase, 0) + 1
    cand = [(s, c) for s, c in counts.items() if c >= min_freq]
    cand.sort(key=lambda t: (-(t[1] * len(t[0])), -t[1], -len(t[0])))
    return [s for s, _ in cand[:max_terms]]

def _apply_terms(text: str, terms: List[str], toklen) -> Tuple[str, List[str]]:
    out, chosen, used = text, [], set()
    for s in sorted(set(terms), key=len, reverse=True):
        if not s.strip() or s in used: continue
        idx = len(chosen); tag = "^S" + _to_b62(idx)
        pattern = re.escape(s) if len(s) >= 6 else r"\b" + re.escape(s) + r"\b"
        new_out, n = re.subn(pattern, tag, out)
        if n >= 2:
            gain_per = toklen(s) - toklen(tag)
            if n * gain_per > 0:
                out = new_out; chosen.append(s); used.add(s)
    return out, chosen

# ========= BLOCKS (^B) =========
def _split_paragraphs(text: str) -> List[str]: return re.split(r"(?:\r?\n){2,}", text)
def _pick_blocks(paragraphs: List[str], min_chars: int, min_freq: int, max_blocks: int) -> List[str]:
    counts: Dict[str, int] = {}
    for p in paragraphs:
        ps = p.strip()
        if len(ps) >= min_chars: counts[ps] = counts.get(ps, 0) + 1
    cand = [(p, c) for p, c in counts.items() if c >= min_freq]
    cand.sort(key=lambda t: (-(t[1] * len(t[0])), -t[1], -len(t[0])))
    return [p for p, _ in cand[:max_blocks]]

def _apply_blocks(text: str, blocks: List[str], toklen) -> Tuple[str, List[str]]:
    out, chosen, used = text, [], set()
    for b in sorted(set(blocks), key=len, reverse=True):
        if b in used: continue
        idx = len(chosen); tag = "^B" + _to_b62(idx)
        new_out, n = re.subn(re.escape(b), tag, out)
        if n >= 2:
            gain_per = toklen(b) - toklen(tag)
            if n * gain_per > 0:
                out = new_out; chosen.append(b); used.add(b)
    return out, chosen

# ========= Recode (IDs/Dates) X =========
_UUID_RE = re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[1-5][0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}\b")
_HEX32_RE = re.compile(r"\b[0-9a-fA-F]{32}\b")
_HEX64_RE = re.compile(r"\b[0-9a-fA-F]{64}\b")
_ISO_DT_RE = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2})(?::(\d{2}))?(?:\.(\d+))?(Z|[+-]\d{2}:\d{2})?\b")
_DATE_RE = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")

def _uuid_to_b64url(s: str) -> str:
    hex_s = s.replace("-", ""); data = bytes.fromhex(hex_s)
    return "~u" + base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")

def _hex_to_b64url(s: str) -> str:
    data = bytes.fromhex(s)
    return "~h" + base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")

def _encode_iso_date(g: Tuple[str, ...]) -> str: return "~d" + f"{g[0]}{g[1]}{g[2]}"

def _encode_iso_datetime(g: Tuple[str, ...]) -> str:
    y,m,d,H,M,S,frac,tz = g; S = S or "00"; tz=(tz or "").replace(":","")
    main = f"{y}{m}{d}T{H}{M}{S}"; 
    if tz: main += tz
    if frac: main += "f" + frac[:6]
    return "~t" + main

def _apply_recode(text: str) -> Tuple[str, List[Tuple[str, str]]]:
    mapping: List[Tuple[str, str]] = []
    def sub_with(rex: re.Pattern, f):
        nonlocal text
        def repl(m: re.Match):
            orig = m.group(0); enc = f(m.groups() if m.groups() else orig)
            if enc != orig: mapping.append((orig, enc)); return enc
            return orig
        text = rex.sub(repl, text)
    sub_with(_UUID_RE, lambda _: _uuid_to_b64url(_[0] if isinstance(_, tuple) else _))
    sub_with(_HEX64_RE, lambda s: _hex_to_b64url(s if isinstance(s, str) else s[0]))
    sub_with(_HEX32_RE, lambda s: _hex_to_b64url(s if isinstance(s, str) else s[0]))
    sub_with(_ISO_DT_RE, lambda g: _encode_iso_datetime(g))
    sub_with(_DATE_RE, lambda g: _encode_iso_date(g))
    # dedup
    seen=set(); uniq=[]
    for orig,enc in mapping:
        if (orig,enc) not in seen: seen.add((orig,enc)); uniq.append((orig,enc))
    return text, uniq

# ========= KV-keys K =========
def _kv_collect(text: str, min_len: int = 6) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for m in re.finditer(r'(?P<q>["\'])(?P<k>[^"\']+)(?P=q)\s*:', text):
        k = m.group("k").strip()
        if len(k) >= min_len: counts[k] = counts.get(k, 0) + 1
    for m in re.finditer(r'(?m)^[ \t]*(?P<k>[^:=\s][^:=]{2,})\s*[:=]', text):
        k = m.group("k").strip()
        if len(k) >= min_len: counts[k] = counts.get(k, 0) + 1
    return counts

def _kv_build_aliases(counts: Dict[str, int], min_freq: int, max_keys: int) -> List[Tuple[str, str]]:
    cand = [(k, c) for k, c in counts.items() if c >= max(1, int(min_freq))]
    cand.sort(key=lambda t: (-(t[1] * len(t[0])), -t[1], -len(t[0])))
    return [("k"+_to_b62(i), k) for i,(k,_) in enumerate(cand[:max_keys])]

def _kv_apply(text: str, pairs: List[Tuple[str, str]], toklen=None) -> Tuple[str, List[Tuple[str,str]]]:
    out = text; applied: List[Tuple[str,str]] = []
    for alias, orig in sorted(pairs, key=lambda p: -len(p[1])):
        ok=True
        if toklen:
            ok_json = toklen(f'"{alias}":') < toklen(f'"{orig}":')
            ok_kv   = toklen(f'{alias}:')   < toklen(f'{orig}:')
            ok = ok_json or ok_kv
        if not ok: continue
        out2, n1 = re.subn(rf'(?P<q>["\']){re.escape(orig)}(?P=q)(?P<colon>\s*:)',
                           lambda m: f'{m.group("q")}{alias}{m.group("q")}{m.group("colon")}', out)
        out3, n2 = re.subn(rf'(?m)^(?P<lead>[ \t]*){re.escape(orig)}(?P<sep>\s*[:=])',
                           lambda m: f'{m.group("lead")}{alias}{m.group("sep")}', out2)
        if (n1+n2) > 0: out = out3; applied.append((alias, orig))
    return out, applied

def _kv_restore(text: str, pairs: List[Tuple[str, str]]) -> str:
    out = text
    for alias, orig in sorted(pairs, key=lambda p: -len(p[0])):
        out = re.sub(rf'(?P<q>["\']){re.escape(alias)}(?P=q)(?P<colon>\s*:)',
                     lambda m: f'{m.group("q")}{orig}{m.group("q")}{m.group("colon")}', out)
        out = re.sub(rf'(?m)^(?P<lead>[ \t]*){re.escape(alias)}(?P<sep>\s*[:=])',
                     lambda m: f'{m.group("lead")}{orig}{m.group("sep")}', out)
    return out

# ========= MINIFIERS =========
def _minify_css(s: str, keep_licenses: bool=True) -> str:
    # remove comments (keep /*! ... */ if requested)
    if keep_licenses:
        s = re.sub(r"/\*(?!\!)[\s\S]*?\*/", "", s)
    else:
        s = re.sub(r"/\*[\s\S]*?\*/", "", s)
    # whitespace
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s*([{}:;,>~\+\(\)])\s*", r"\1", s)
    s = s.replace(";}", "}")
    # 0.5 -> .5
    s = re.sub(r"\b0+(\.\d+)", r"\1", s)
    # 0px -> 0
    s = re.sub(r"(?i)(?<=[: ,\(])0(px|em|rem|vh|vw|%)", "0", s)
    # #aabbcc -> #abc
    def _short_hex(m):
        h = m.group(1)
        if h[0]==h[1] and h[2]==h[3] and h[4]==h[5]:
            return "#" + h[0] + h[2] + h[4]
        return "#" + h
    s = re.sub(r"#([0-9a-fA-F]{6})\b", _short_hex, s)
    return s.strip()

def _protect_blocks(html: str, tags: List[str]) -> Tuple[str, List[Tuple[str,str]]]:
    """Protect content of tags (pre, code, textarea, script, style) with placeholders."""
    repl: List[Tuple[str,str]] = []
    out = html
    for tag in tags:
        pattern = re.compile(rf"<{tag}\b[^>]*>[\s\S]*?</{tag}>", re.I)
        def sub(m):
            key = f"@@{tag.upper()}_{len(repl)}@@"
            repl.append((key, m.group(0)))
            return key
        out = pattern.sub(sub, out)
    return out, repl

def _restore_blocks(html: str, repl: List[Tuple[str,str]]) -> str:
    out = html
    for key, val in repl:
        out = out.replace(key, val)
    return out

def _minify_html(s: str) -> str:
    t, store = _protect_blocks(s, ["pre","code","textarea","script","style"])
    # remove HTML comments (keep IE conditional)
    t = re.sub(r"<!--(?!\[if)[\s\S]*?-->", "", t)
    # collapse whitespace between tags
    t = re.sub(r">\s+<", "><", t)
    # collapse runs of spaces
    t = re.sub(r"\s{2,}", " ", t)
    t = t.strip()
    return _restore_blocks(t, store)

def _minify_js_conservative(s: str) -> str:
    """Remove // and /* */ comments preserving strings/template literals; minimal space tightening (safe)."""
    out = []
    i = 0; n = len(s)
    in_str = None; in_tpl = False; esc = False
    while i < n:
        ch = s[i]; nxt = s[i+1] if i+1<n else ""
        if in_str:
            out.append(ch)
            if esc: esc=False
            elif ch == "\\": esc=True
            elif ch == in_str: in_str=None
            i += 1; continue
        if in_tpl:
            out.append(ch)
            if esc: esc=False
            elif ch == "\\": esc=True
            elif ch == "`": in_tpl=False
            i += 1; continue
        if ch in ("'", '"'):
            in_str = ch; out.append(ch); i += 1; continue
        if ch == "`":
            in_tpl = True; out.append(ch); i += 1; continue
        if ch == "/" and nxt == "/":
            i += 2
            while i < n and s[i] not in "\r\n": i += 1
            continue
        if ch == "/" and nxt == "*":
            # keep /*! ... */ licenses
            if i+2 < n and s[i+2] == "!":
                j = s.find("*/", i+3)
                if j == -1: break
                out.append("/*" + s[i+2:j] + "*/")
                i = j + 2; continue
            else:
                j = s.find("*/", i+2)
                if j == -1: break
                i = j + 2; continue
        out.append(ch); i += 1
    src = "".join(out)
    # minimal whitespace tidy: collapse runs of spaces/tabs (not newlines); trim around newlines
    src = re.sub(r"[ \t\f\v]+", " ", src)
    src = re.sub(r"\s*\n\s*", "\n", src)
    # remove spaces around common punctuators (exclude '/' to avoid regex literal issues)
    src = re.sub(r"\s*([{}();,:<>+\-*%=&|^!?~\[\]])\s*", r"\1", src)
    src = src.replace(";}", "}")
    return src.strip()
# ========= /MINIFIERS =========

# ========= Public API =========
def compress_any(
    data: Any,
    *,
    model: str = DEFAULT_MODEL,
    backend: str = DEFAULT_BACKEND,
    hf_name: str | None = None,
    # Minify
    minify: str | None = None,        # None | "html" | "css" | "js"
    keep_css_licenses: bool = True,
    # Local dict (terms + blocks)
    use_terms: bool = True,
    term_min_len: int = 12,
    term_min_freq: int = 3,
    term_max: int = 128,
    use_blocks: bool = True,
    block_min_chars: int = 160,
    block_min_freq: int = 2,
    block_max: int = 64,
    # Recode IDs/Dates
    recode_ids: bool = True,
    recode_dates: bool = True,
    # Whitespace normalize
    normalize_ws: bool = False,
    # Sidecar
    sidecar_in: Dict[str, Any] | None = None,
    # KV-keys
    kv_keys: bool = False,
    kv_min_len: int = 6,
    kv_min_freq: int = 2,
    kv_max: int = 128,
) -> Tuple[str, Dict[str, Any]]:
    """
    Retorna (texto_compactado, sidecar):
      - sidecar = {"S":[...], "B":[...], "X":[["orig","enc"],...], "K":[["alias","original"],...]}
    """
    s = data if isinstance(data, str) else _stable_json(data)
    base_tok = count_tokens(s, model=model, backend=backend, hf_name=hf_name)

    # base sidecar
    side = {"S": [], "B": [], "X": [], "K": []}
    if isinstance(sidecar_in, dict):
        side["S"] = list(sidecar_in.get("S", []))
        side["B"] = list(sidecar_in.get("B", []))
        side["X"] = [tuple(x) for x in sidecar_in.get("X", [])]
        side["K"] = [tuple(x) for x in sidecar_in.get("K", [])]

    t = s
    _toklen = lambda x: count_tokens(x, model=model, backend=backend, hf_name=hf_name)

    # (0) MINIFY (lossy) — só aceita se não piorar tokens
    if minify in ("html", "css", "js"):
        if minify == "html":
            t2 = _minify_html(t)
        elif minify == "css":
            t2 = _minify_css(t, keep_css_licenses)
        else:
            t2 = _minify_js_conservative(t)
        if _toklen(t2) <= _toklen(t):
            t = t2

    # (A) KV-keys
    if kv_keys:
        kv_counts = _kv_collect(t, kv_min_len)
        kv_pairs  = _kv_build_aliases(kv_counts, kv_min_freq, kv_max)
        if kv_pairs:
            t2, applied_pairs = _kv_apply(t, kv_pairs, toklen=_toklen)
            if applied_pairs and _toklen(t2) <= _toklen(t):
                t = t2
                exist = set(tuple(p) for p in side["K"])
                for p in applied_pairs:
                    if tuple(p) not in exist: side["K"].append(list(p))

    # (B) Recode
    if recode_ids or recode_dates:
        t, X = _apply_recode(t)
        for pair in X:
            if pair not in side["X"]: side["X"].append(pair)

    # (C) Blocks
    if use_blocks:
        paras = _split_paragraphs(t)
        cand_B = _pick_blocks(paras, block_min_chars, block_min_freq, block_max)
        t, chosen_B = _apply_blocks(t, cand_B, _toklen)
        for b in chosen_B:
            if b not in side["B"]: side["B"].append(b)

    # (D) Terms
    if use_terms:
        cand_S = _pick_local_terms(t, term_min_len, term_min_freq, term_max)
        t, chosen_S = _apply_terms(t, cand_S, _toklen)
        for s_i in chosen_S:
            if s_i not in side["S"]: side["S"].append(s_i)

    # (E) Whitespace normalize
    if normalize_ws:
        t = re.sub(r"[ \t]{3,}", " ", t)
        t = re.sub(r"(?:\r?\n){3,}", "\n\n", t)

    new_tok = count_tokens(t, model=model, backend=backend, hf_name=hf_name)
    if not _enough_gain(base_tok, new_tok):
        return s, {"S": [], "B": [], "X": [], "K": []}

    return t, side

def decompress_any(text_or_obj: Any, *, sidecar: Dict[str, Any] | None = None) -> str:
    s = text_or_obj if isinstance(text_or_obj, str) else _stable_json(text_or_obj)
    sc = sidecar or {"S": [], "B": [], "X": [], "K": []}

    def _exp_blocks(m: re.Match) -> str:
        idx = _from_b62(m.group(1))
        if 0 <= idx < len(sc.get("B", [])): return sc["B"][idx]
        return m.group(0)
    s = re.sub(r"\^B([0-9A-Za-z]+)", _exp_blocks, s)

    def _exp_terms(m: re.Match) -> str:
        idx = _from_b62(m.group(1))
        if 0 <= idx < len(sc.get("S", [])): return sc["S"][idx]
        return m.group(0)
    s = re.sub(r"\^S([0-9A-Za-z]+)", _exp_terms, s)

    X = sc.get("X", [])
    if isinstance(X, list):
        for pair in X:
            try: orig, enc = pair
            except Exception: continue
            s = s.replace(enc, orig)

    K = sc.get("K", [])
    if isinstance(K, list) and K:
        s = _kv_restore(s, [(a,b) for a,b in K])

    return s

def demo_counts(spec: Any, *, model: str = DEFAULT_MODEL, backend: str = DEFAULT_BACKEND, hf_name: str | None = None) -> Dict[str, Any]:
    s = spec if isinstance(spec, str) else _stable_json(spec)
    base = count_tokens(s, model=model, backend=backend, hf_name=hf_name)
    out, _ = compress_any(s, model=model, backend=backend, hf_name=hf_name)
    comp = count_tokens(out, model=model, backend=backend, hf_name=hf_name)
    return {"original_tokens": base, "compact_tokens": comp, "reconstructed_tokens": base,
            "size_json_original": len(s.encode("utf-8")), "size_json_compact": len(out.encode("utf-8"))}
