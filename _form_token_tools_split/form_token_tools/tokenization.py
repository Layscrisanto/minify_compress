# -*- coding: utf-8 -*-
"""Tokenization backends and caches (HF / tiktoken / Ollama)."""
from __future__ import annotations

from typing import Any, Dict, Tuple

import requests  # Ollama backend
try:
    import tiktoken  # OpenAI-style tokenization (optional)
except ImportError:
    tiktoken = None  # torna opcional
import importlib.util
from .config import DEFAULT_BACKEND, DEFAULT_HF_TOKENIZER, OLLAMA_TO_HF
from .io_utils import _sha12

# Caches
_HF_TOKENIZER_CACHE: Dict[str, Any] = {}
_TOK_CACHE: Dict[Tuple[str, str, str], int] = {}


# ---------------------------
# Helpers
# ---------------------------

def _hf_name_from_model(model: str | None) -> str:
    if not model:
        return DEFAULT_HF_TOKENIZER
    key = (model or "").lower().replace("ollama:", "").replace("ollama/", "").replace(" ", "")
    return OLLAMA_TO_HF.get(key, DEFAULT_HF_TOKENIZER)


def _get_hf_tokenizer(name: str):
    """Lazy-load e cacheia o AutoTokenizer HF."""
    if name in _HF_TOKENIZER_CACHE:
        return _HF_TOKENIZER_CACHE[name]
    try:
        from transformers import AutoTokenizer  # lazy import
    except ImportError as e:
        raise RuntimeError(
            "Transformers não está instalado. Instale com: pip install transformers"
        ) from e
    tok = AutoTokenizer.from_pretrained(name, use_fast=True)
    # Evita warnings de comprimento máximo
    tok.model_max_length = int(1e12)
    _HF_TOKENIZER_CACHE[name] = tok
    return tok


def _count_hf(text: str, hf_name: str) -> int:
    """Conta tokens com HF em chunks grandes (evita warning/estouro)."""
    tok = _get_hf_tokenizer(hf_name)
    CHUNK = 100_000  # chars
    total = 0
    for i in range(0, len(text), CHUNK):
        total += len(tok.encode(text[i:i + CHUNK], add_special_tokens=False))
    return total


def count_tokens_tiktoken(text: str, model: str) -> int:
    if tiktoken is None:
        # fallback leve: conta chars como proxy quando tiktoken não existir
        # (melhor instalar tiktoken se quiser esta rota)
        return len(text)
    try:
        enc = tiktoken.encoding_for_model(model)
    except Exception:
        enc = tiktoken.get_encoding("cl100k_base")
    return len(enc.encode(text))


def count_tokens_ollama(text: str, model: str) -> int:
    url = "http://localhost:11434/api/generate"
    payload = {"model": model, "prompt": text, "stream": False, "options": {"num_predict": 0}}
    r = requests.post(url, json=payload, timeout=800)
    r.raise_for_status()
    data = r.json()
    if "prompt_eval_count" in data:
        return int(data["prompt_eval_count"])
    if "eval_count" in data:
        return int(data["eval_count"])
    raise RuntimeError(f"Resposta inesperada do modelo Ollama: {data}")


def _best_backend() -> str:
    """Escolhe backend automaticamente conforme libs disponíveis (HF > tiktoken > ollama)."""
    if importlib.util.find_spec("transformers") is not None:
        return "hf"
    if importlib.util.find_spec("tiktoken") is not None:
        return "tiktoken"
    return "ollama"


def _tok_raw(text: str, model: str, backend: str, hf_name: str | None) -> int:
    if backend == "hf":
        return _count_hf(text, hf_name or _hf_name_from_model(model))
    if backend == "tiktoken":
        return count_tokens_tiktoken(text, model or "cl100k_base")
    if backend == "ollama":
        return count_tokens_ollama(text, model or "llama3")
    raise ValueError(f"Backend desconhecido: {backend}")


def _tok(text: str, model: str | None, backend: str, hf_name: str | None) -> int:
    """Wrapper com cache."""
    b = (backend or "").lower()
    if b == "auto":
        b = _best_backend()
    resolved_hf = _hf_name_from_model(model) if b == "hf" else ""
    key = (b, model or "", (hf_name or resolved_hf) + ":" + _sha12(text))
    if key in _TOK_CACHE:
        return _TOK_CACHE[key]
    val = _tok_raw(text, model or "", b, hf_name or resolved_hf)
    _TOK_CACHE[key] = val
    return val


# ---------------------------
# Public API
# ---------------------------

def count_tokens(s: str, model: str | None = None, backend: str = DEFAULT_BACKEND, hf_name: str | None = None) -> int:
    """
    Conta tokens usando o backend escolhido.
    - backend='hf'     → informe --hf-name (ex.: 'Qwen/Qwen2.5-3B-Instruct') ou model mapeável
    - backend='tiktoken'
    - backend='ollama'
    - backend='auto'   → escolhe em tempo de execução
    """
    return _tok(s, model, backend, hf_name)


# Compat: alguns módulos antigos podem chamar _tok diretamente
__all__ = ["count_tokens", "_tok", "_count_hf", "count_tokens_tiktoken", "count_tokens_ollama"]
