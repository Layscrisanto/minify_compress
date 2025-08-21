# -*- coding: utf-8 -*-
"""Configuration: defaults, short keys, type aliases, thresholds."""
from typing import Any, Dict

DEFAULT_MODEL = "qwen2.5:3b"
DEFAULT_BACKEND = "auto"  # auto | hf | tiktoken | ollama
DEFAULT_HF_TOKENIZER = "Qwen/Qwen2.5-3B-Instruct"

OLLAMA_TO_HF = {
    "llama3": "meta-llama/Meta-Llama-3-8B",
    "llama3.1": "meta-llama/Meta-Llama-3.1-8B",
    "mistral": "mistralai/Mistral-7B-v0.1",
    "mixtral": "mistralai/Mixtral-8x7B-v0.1",
    "qwen2": "Qwen/Qwen2-7B",
    "qwen2.5": "Qwen/Qwen2.5-7B",
    "qwen2.5:3b": "Qwen/Qwen2.5-3B-Instruct",
    "phi3": "microsoft/Phi-3-mini-4k-instruct",
}

SHORT_KEYS: Dict[str, str] = {
    "form": "F", "fields": "f", "type": "t", "label": "l", "name": "n",
    "required": "r", "options": "o", "placeholder": "ph", "help": "h",
    "validation": "v", "pattern": "p", "minLength": "mi", "maxLength": "ma",
    "min": "mn", "max": "mx", "default": "d", "format": "ft", "mask": "mk",
    "section": "s", "conditional": "c", "dependsOn": "dep", "equals": "eq",
    "unique": "uq", "example": "ex", "examples": "xs", "hint": "hi",
}

TYPE_ALIASES: Dict[str, Dict[str, Any]] = {
    "email": {"t": "str", "v": {"p": r"^[^\s@]+@[^\s@]+\.[^\s@]+$"}},
    "cpf": {"t": "str", "v": {"p": r"^\d{3}\.\d{3}\.\d{3}\-\d{2}$"}},
    "cnpj": {"t": "str", "v": {"p": r"^\d{2}\.\d{3}\.\d{3}/\d{4}\-\d{2}$"}},
    "phone_br": {"t": "str", "v": {"p": r"^\(?\d{2}\)?\s?\d{4,5}\-?\d{4}$"}},
    "postal_br": {"t": "str", "v": {"p": r"^\d{5}\-?\d{3}$"}},
    "date": {"t": "date"}, "datetime": {"t": "datetime"},
    "number": {"t": "num"}, "integer": {"t": "int"},
    "boolean": {"t": "bool"}, "string": {"t": "str"},
}

# Margens mínimas de ganho
MIN_ABS_GAIN = 1
MIN_REL_GAIN = 0.0
