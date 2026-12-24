"""Pontuação de texto usando log-probabilidade de n-gramas (trigramas/tetragramas)."""

from __future__ import annotations

import math
import string
from functools import lru_cache

from krypta.scoring.frequencies import QUADGRAM_COUNTS, TRIGRAM_COUNTS, Language

_ASCII_LETTERS = set(string.ascii_lowercase)


@lru_cache(maxsize=8)
def _build_log_table(lang: Language, n: int) -> tuple[dict[str, float], float]:
    """Constrói tabela de ``log10(p)`` e penalidade de floor para n-gramas ausentes."""
    if n == 3:
        raw = TRIGRAM_COUNTS[lang]
    elif n == 4:
        raw = QUADGRAM_COUNTS[lang]
    else:
        raise ValueError(f"Tamanho de n-grama não suportado: {n}. Use 3 ou 4.")

    # Garante apenas chaves com comprimento exato == n.
    cleaned = {k: v for k, v in raw.items() if len(k) == n and v > 0}
    total = sum(cleaned.values())
    if total == 0:
        raise ValueError(f"Tabela de {n}-gramas vazia para idioma '{lang.value}'.")

    log_probs = {gram: math.log10(count / total) for gram, count in cleaned.items()}
    floor = math.log10(0.01 / total)
    return log_probs, floor


def normalize_letters(text: str) -> str:
    """Mantém apenas letras ASCII ``a-z`` em minúsculas."""
    return "".join(ch for ch in text.lower() if ch in _ASCII_LETTERS)


def ngram_log_score(
    text: str,
    lang: Language = Language.EN,
    n: int = 3,
    average: bool = False,
) -> float:
    """Calcula a soma (ou média) das log-probabilidades de n-gramas em ``text``.

    Valores **maiores** (menos negativos) indicam maior semelhança com ``lang``.
    """
    letters = normalize_letters(text)
    if len(letters) < n:
        return float("-inf")

    log_probs, floor = _build_log_table(lang, n)
    num_ngrams = len(letters) - n + 1
    total_score = 0.0

    for i in range(num_ngrams):
        gram = letters[i : i + n]
        total_score += log_probs.get(gram, floor)

    return total_score / num_ngrams if average else total_score
