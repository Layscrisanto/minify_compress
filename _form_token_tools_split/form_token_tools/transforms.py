# -*- coding: utf-8 -*-
"""Pure-ish transforms: key minify/expand, aliases, dedupe, D-table, numeric grouping, CTX ops."""
import json
import re
from typing import Any, Dict, List
from .config import SHORT_KEYS, TYPE_ALIASES, MIN_ABS_GAIN, MIN_REL_GAIN
from .io_utils import _stable_json, _read_text_auto, _write_utf8

def _minify_keys(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {SHORT_KEYS.get(k, k): _minify_keys(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_minify_keys(v) for v in obj]
    return obj

def _expand_keys(obj: Any) -> Any:
    inv = {v: k for k, v in SHORT_KEYS.items()}
    if isinstance(obj, dict):
        return {inv.get(k, k): _expand_keys(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_expand_keys(v) for v in obj]
    return obj

def _enough_gain(old_tok: int, new_tok: int) -> bool:
    if new_tok >= old_tok:
        return False
    abs_gain = old_tok - new_tok
    rel_gain = abs_gain / max(1, old_tok)
    return abs_gain >= MIN_ABS_GAIN or rel_gain >= MIN_REL_GAIN

def _adaptive_limits(spec_len: int) -> tuple[int, int, int]:
    # (min_len_for_D, min_opts_for_R, min_help_for_R)
    if spec_len < 5_000:   return (10, 8, 140)
    if spec_len < 30_000:  return (8, 6, 100)
    return (6, 6, 80)

def _is_enum_like_list(vals: Any) -> bool:
    if not isinstance(vals, list) or len(vals) < 2 or len(vals) > 200:
        return False
    ok = 0
    for v in vals:
        if isinstance(v, (str, int)):
            ok += 1
        elif isinstance(v, dict) and ("label" in v or "l" in v) and ("value" in v or "v" in v):
            ok += 1
    return ok == len(vals)

def _map_strings_safe(obj: Any, mapper) -> Any:
    if isinstance(obj, str):
        return mapper(obj)
    if isinstance(obj, list):
        return [_map_strings_safe(v, mapper) for v in obj]
    if isinstance(obj, dict):
        return {k: _map_strings_safe(v, mapper) for k, v in obj.items()}
    return obj

def _collect_strings_for_D(spec: Dict[str, Any], min_len_for_D: int) -> Dict[str, int]:
    """Coleta TODAS as strings relativamente longas no JSON (não só help/label/ph)."""
    counts: Dict[str, int] = {}

    def push(s: str):
        if not isinstance(s, str):
            return
        s2 = s.strip()
        # só conta textos “grandes” (evita poluir a tabela $D)
        if len(s2) >= min_len_for_D and len(s2) <= 400:
            counts[s2] = counts.get(s2, 0) + 1

    def walk(x: Any):
        if isinstance(x, str):
            push(x)
        elif isinstance(x, dict):
            for _, v in x.items():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)

    walk(spec)
    return counts


def _apply_D_refs_safe(spec: Dict[str, Any], table: Dict[str, int]) -> Dict[str, Any]:
    idx_map = {s: i for i, s in enumerate(table.keys())}
    def repl(x: Any) -> Any:
        if isinstance(x, str) and x in idx_map:
            return {"$D": idx_map[x]}
        return x
    return _map_strings_safe(spec, repl)

def _string_table(counts: Dict[str, int], min_freq: int) -> Dict[str, int]:
    items = sorted([(s, c) for s, c in counts.items() if c >= min_freq], key=lambda t: (-t[1], -len(t[0])))
    out: Dict[str, int] = {}
    for s, _ in items:
        out[s] = len(out)
    return out

def _apply_type_alias(field: Dict[str, Any]) -> Dict[str, Any]:
    t = field.get("type") or field.get("t")
    if isinstance(t, str) and t in TYPE_ALIASES:
        alias = json.loads(json.dumps(TYPE_ALIASES[t]))
        if "validation" in field or "v" in field:
            v_user = field.get("validation") or field.get("v")
            v_alias = alias.get("v", {})
            alias["v"] = {**v_alias, **v_user}
        for k in ["name","label","required","options","placeholder","help","default",
                  "section","conditional","dependsOn","equals","unique","example",
                  "examples","hint","pattern","mask","minLength","maxLength",
                  "min","max","format"]:
            if k in field:
                alias[k] = field[k]
        return alias
    return field

def _dedupe_options(field: Dict[str, Any]) -> Dict[str, Any]:
    opts = field.get("options") or field.get("o")
    if not isinstance(opts, list) or len(opts) < 3:
        return field
    seen = set()
    out = []
    for v in opts:
        key = None
        if isinstance(v, (str, int)):
            key = ("sv", str(v))
        elif isinstance(v, dict):
            lbl = v.get("label") or v.get("l")
            val = v.get("value") or v.get("v")
            if isinstance(lbl, (str, int)) and isinstance(val, (str, int)):
                key = ("dv", str(lbl), str(val))
        if key and key not in seen:
            seen.add(key)
            out.append(v)
    if "options" in field: field["options"] = out
    if "o" in field: field["o"] = out
    return field

def _group_numeric_suffix_fields(spec: Dict[str, Any]) -> Dict[str, Any]:
    spec2 = json.loads(_stable_json(spec))
    fields = spec2.get("fields")
    if not isinstance(fields, list) or len(fields) < 3:
        return spec2
    out: List[Any] = []
    i = 0; n = len(fields)
    def _same_base(a: Dict[str, Any], b: Dict[str, Any]) -> bool:
        keys = ["type","required","placeholder","validation","options","format","mask","section","conditional","dependsOn","equals","unique"]
        for k in keys:
            if a.get(k) != b.get(k):
                return False
        return True
    while i < n:
        f0 = fields[i]
        if not isinstance(f0, dict):
            out.append(f0); i += 1; continue
        name0 = f0.get("name") or f0.get("n")
        if not isinstance(name0, str):
            out.append(f0); i += 1; continue
        m = re.match(r"^([A-Za-z_]+)(\d+)$", name0)
        if not m:
            out.append(f0); i += 1; continue
        base_name, n0 = m.group(1), int(m.group(2))
        helps = []
        ph_over = []
        ok = True
        j = i
        while j < n:
            fj = fields[j]
            if not isinstance(fj, dict): break
            nj = (fj.get("name") or fj.get("n"))
            if not isinstance(nj, str): break
            mm = re.match(rf"^{re.escape(base_name)}(\d+)$", nj)
            if not mm: break
            if not _same_base(f0, fj): break
            helps.append(fj.get("help") or fj.get("h"))
            ph_over.append(fj.get("placeholder") or fj.get("ph"))
            j += 1
        run_len = j - i
        last_num = (int(m.group(2)) + run_len - 1) if run_len > 0 else n0
        # Guard de sequência estrita
        for k in range(run_len):
            expected = n0 + k
            namek = fields[i+k].get("name") or fields[i+k].get("n")
            if namek != f"{base_name}{expected}":
                ok = False; break
        if not ok or run_len < 4:
            out.append(f0); i += 1; continue
        # Monta @rep
        lp = len(base_name)
        nL = n0
        np = len(str(last_num))
        base: Dict[str, Any] = {}
        for k in ["type","required","placeholder","validation","options","format","mask","section","conditional","dependsOn","equals","unique"]:
            if k in f0: base[k] = f0[k]
        rep = {"@rep": {"s": nL, "e": last_num, "lp": lp, "np": np, "b": base, "ov": {}}}
        if any(h is not None for h in helps):
            rep["@rep"]["ov"]["h"] = helps
        if any(ph_over[k] != base.get("placeholder") for k in range(len(ph_over))):
            rep["@rep"]["ov"]["ph"] = ph_over
        out.append(rep)
        i = j
    spec2["fields"] = out
    return spec2

def _ctx_load(path: str | None) -> Dict[str, Any]:
    if not path: return {"g": []}
    try:
        data = json.loads(_read_text_auto(path))
        if not isinstance(data, dict) or "g" not in data or not isinstance(data["g"], list):
            return {"g": []}
        return {"g": [str(x) for x in data["g"]]}
    except Exception:
        return {"g": []}

def _ctx_save(path: str | None, ctx: Dict[str, Any]) -> None:
    if not path: return
    _write_utf8(json.dumps(ctx, ensure_ascii=False, indent=2), path)

def _apply_ctx_refs_safe(spec: Dict[str, Any], ctx: Dict[str, Any]) -> Dict[str, Any]:
    g = [str(x) for x in ctx.get("g", [])]
    def repl(x: Any) -> Any:
        if isinstance(x, str):
            m = re.match(r"^\^(\d+)$", x.strip())
            if m:
                idx = int(m.group(1))
                if 0 <= idx < len(g):
                    return g[idx]
        return x
    return _map_strings_safe(spec, repl)

def _collect_new_ctx_candidates(spec: Dict[str, Any], min_len: int, min_freq: int) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    def push(s: str):
        if not isinstance(s, str): return
        s2 = s.strip()
        if len(s2) >= min_len and len(s2) <= 400:
            counts[s2] = counts.get(s2, 0) + 1
    def walk(x: Any):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ("help","h","placeholder","ph","label","l","hint","hi"):
                    if isinstance(v, str): push(v)
                walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    walk(spec)
    return {s: c for s, c in counts.items() if c >= min_freq}
