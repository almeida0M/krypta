"""Testes unitários do motor estatístico (χ² e log-probabilidade de n-gramas)."""

from __future__ import annotations

import math
import random

import pytest

from krypta.scoring import (
    Language,
    chi_squared_bytes_score,
    chi_squared_score,
    ngram_log_score,
)

EN_SAMPLE = (
    "It is a truth universally acknowledged that a single man in possession of a "
    "good fortune must be in want of a wife and this truth is well known."
)

PT_SAMPLE = (
    "A criptoanálise estatística permite recuperar mensagens cifradas comparando "
    "a frequência das letras e dos trigramas com o comportamento esperado do idioma."
)

NOISE_SAMPLE = "xqzjvkxqzjvkxqzjvkxqzjvkxqzjvkxqzjvkxqzjvkxqzjvkxqzjvkxqzjvk"


def test_chi_squared_prefers_real_english_over_noise() -> None:
    assert chi_squared_score(EN_SAMPLE, Language.EN) < chi_squared_score(NOISE_SAMPLE, Language.EN)


def test_chi_squared_prefers_real_portuguese_over_noise() -> None:
    assert chi_squared_score(PT_SAMPLE, Language.PT) < chi_squared_score(NOISE_SAMPLE, Language.PT)


def test_chi_squared_blind_to_letter_order() -> None:
    letters = list(EN_SAMPLE)
    random.Random(42).shuffle(letters)
    scrambled = "".join(letters)

    score_real = chi_squared_score(EN_SAMPLE, Language.EN)
    score_scrambled = chi_squared_score(scrambled, Language.EN)
    assert math.isclose(score_real, score_scrambled, rel_tol=1e-9)


def test_ngrams_beats_scrambled_letters() -> None:
    letters = list(EN_SAMPLE)
    random.Random(42).shuffle(letters)
    scrambled = "".join(letters)

    assert ngram_log_score(EN_SAMPLE, Language.EN, n=3) > ngram_log_score(scrambled, Language.EN, n=3)
    assert ngram_log_score(EN_SAMPLE, Language.EN, n=4) > ngram_log_score(scrambled, Language.EN, n=4)


def test_language_discrimination_en_vs_pt() -> None:
    assert ngram_log_score(EN_SAMPLE, Language.EN, n=3) > ngram_log_score(EN_SAMPLE, Language.PT, n=3)
    assert ngram_log_score(PT_SAMPLE, Language.PT, n=3) > ngram_log_score(PT_SAMPLE, Language.EN, n=3)


def test_chi_squared_bytes_penalizes_non_printable() -> None:
    clean = EN_SAMPLE.encode("ascii")
    corrupted = clean + bytes([0x00, 0x01, 0x02, 0xFF, 0xFE, 0x80, 0x90])
    assert chi_squared_bytes_score(clean, Language.EN) < chi_squared_bytes_score(corrupted, Language.EN)


def test_chi_squared_empty_returns_inf() -> None:
    assert chi_squared_score("12345!!!", Language.EN) == float("inf")
    assert chi_squared_bytes_score(b"", Language.EN) == float("inf")


def test_ngram_invalid_n_raises() -> None:
    with pytest.raises(ValueError, match="não suportado"):
        ngram_log_score(EN_SAMPLE, Language.EN, n=5)
