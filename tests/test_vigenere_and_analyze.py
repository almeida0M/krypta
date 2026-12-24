"""Testes unitários e de integração para Vigenère e análise exploratória."""

from __future__ import annotations

import os

from typer.testing import CliRunner

from krypta.attacks import (
    analyze_ciphertext,
    crack_vigenere,
    index_of_coincidence,
    repeating_key_xor,
    shannon_entropy,
    vigenere_decrypt,
    vigenere_encrypt,
)
from krypta.cli import app
from krypta.scoring import Language

runner = CliRunner()

EN_TEXT = (
    "It is a truth universally acknowledged that a single man in possession of a "
    "good fortune must be in want of a wife. However little known the feelings or "
    "views of such a man may be on his first entering a neighbourhood, this truth is "
    "so well fixed in the minds of the surrounding families, that he is considered "
    "the rightful property of some one or other of their daughters."
)

PT_TEXT = (
    "A criptoanalise estatistica permite recuperar mensagens cifradas comparando a "
    "frequencia das letras e dos trigramas com o comportamento esperado do idioma "
    "portugues. Mesmo quando a chave secreta e desconhecida, o indice de coincidencia "
    "revela o periodo da repeticao e permite quebrar cada coluna de forma independente."
)


def test_ioc_real_text_higher_than_vigenere() -> None:
    ciphertext = vigenere_encrypt(EN_TEXT, "lemon")
    assert index_of_coincidence(EN_TEXT) > 0.060
    assert index_of_coincidence(ciphertext) < index_of_coincidence(EN_TEXT)


def test_vigenere_roundtrip() -> None:
    ct = vigenere_encrypt("Attack at Dawn!", "lemon")
    assert vigenere_decrypt(ct, "lemon") == "Attack at Dawn!"


def test_crack_vigenere_english() -> None:
    ct = vigenere_encrypt(EN_TEXT, "secret")
    results = crack_vigenere(ct, lang=Language.EN, min_len=2, max_len=12, top_k=5)
    assert results
    assert results[0].key == "secret"
    assert results[0].plaintext == EN_TEXT


def test_crack_vigenere_portuguese() -> None:
    ct = vigenere_encrypt(PT_TEXT, "chave")
    results = crack_vigenere(ct, lang=Language.PT, min_len=2, max_len=12, top_k=5)
    assert results
    assert results[0].key == "chave"
    assert results[0].plaintext == PT_TEXT


def test_shannon_entropy_constant_vs_random() -> None:
    assert shannon_entropy(b"A" * 100) == 0.0
    assert shannon_entropy(os.urandom(2048)) > 7.5


def test_analyze_detects_vigenere_hypothesis() -> None:
    ct = vigenere_encrypt(EN_TEXT, "cipher").encode("ascii")
    report = analyze_ciphertext(ct)
    assert any("Vigenère" in h for h in report.hypotheses)


def test_analyze_detects_xor_hypothesis() -> None:
    ct = repeating_key_xor(EN_TEXT.encode("ascii"), b"\x9f\x3a\xc1\x7e")
    report = analyze_ciphertext(ct)
    assert any("XOR" in h for h in report.hypotheses)


def test_cli_analyze_and_vigenere_crack() -> None:
    ct = vigenere_encrypt(EN_TEXT, "lemon")
    res_analyze = runner.invoke(app, ["analyze", ct, "--format", "text"])
    assert res_analyze.exit_code == 0
    assert "Entropia de Shannon" in res_analyze.output

    res_vig = runner.invoke(app, ["vigenere-crack", ct, "--format", "text", "--lang", "en"])
    assert res_vig.exit_code == 0
    assert "lemon" in res_vig.output
