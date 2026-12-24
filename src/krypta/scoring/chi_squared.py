"""Pontuação de texto usando o teste Qui-Quadrado (χ²)."""

from __future__ import annotations

import string
from collections import Counter

from krypta.scoring.frequencies import LETTER_FREQUENCIES, Language

_ASCII_LETTERS = set(string.ascii_lowercase)
_PRINTABLE_BYTES = set(string.printable.encode("ascii"))
_TEXT_BYTES = set((string.ascii_letters + " \t\r\n.,;:'\"-?!()").encode("ascii"))
_SPACE_EXPECTED_FREQ = 0.16


def chi_squared_score(text: str, lang: Language = Language.EN) -> float:
    """Calcula a estatística χ² comparando letras de ``text`` com ``lang``.

    Valores **menores** indicam maior semelhança com o idioma alvo.
    Ignora caracteres que não sejam letras ASCII ``a-z``.
    Se não houver nenhuma letra, retorna ``float("inf")``.
    """
    filtered = [ch for ch in text.lower() if ch in _ASCII_LETTERS]
    total = len(filtered)
    if total == 0:
        return float("inf")

    counts = Counter(filtered)
    expected_freqs = LETTER_FREQUENCIES[lang]

    score = 0.0
    for letter, freq in expected_freqs.items():
        observed = counts.get(letter, 0)
        expected = total * freq
        score += ((observed - expected) ** 2) / expected
    return score


def chi_squared_bytes_score(
    data: bytes,
    lang: Language = Language.EN,
    non_printable_penalty: float = 1000.0,
    symbol_penalty: float = 200.0,
) -> float:
    """Variante de χ² para ``bytes`` que penaliza não imprimíveis, símbolos e falta de espaços.

    Útil para criptoanálise de XOR em que chaves erradas produzem bytes
    de controle, dígitos/símbolos no lugar de letras ou eliminam os espaços.
    Valores **menores** são melhores.
    """
    if not data:
        return float("inf")

    non_printable = sum(1 for b in data if b not in _PRINTABLE_BYTES)
    unusual_symbols = sum(1 for b in data if b in _PRINTABLE_BYTES and b not in _TEXT_BYTES)
    text = data.decode("latin-1")
    base_score = chi_squared_score(text, lang=lang)
    if base_score == float("inf"):
        return base_score

    n = len(data)
    observed_spaces = data.count(0x20)
    expected_spaces = n * _SPACE_EXPECTED_FREQ
    space_chi2 = ((observed_spaces - expected_spaces) ** 2) / expected_spaces

    return (
        base_score
        + space_chi2
        + (non_printable / n) * non_printable_penalty
        + (unusual_symbols / n) * symbol_penalty
    )
