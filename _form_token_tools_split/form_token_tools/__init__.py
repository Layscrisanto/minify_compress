# form_token_tools/__init__.py

from .codec import (
    compress_any,
    decompress_any,
    demo_counts,
)
from .tokenization import count_tokens

# Compatibilidade retroativa (se algum código ainda importar compress_text_spec)
compress_text_spec = compress_any

__all__ = [
    "compress_any",
    "decompress_any",
    "demo_counts",
    "count_tokens",
    "compress_text_spec",  # alias
]
