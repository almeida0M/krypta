"""Testes unitários e de integração do ataque XOR com chave repetida."""

from __future__ import annotations

import base64

import pytest
from typer.testing import CliRunner

from krypta.attacks import (
    crack_repeating_key_xor,
    crack_single_byte_xor,
    hamming_distance,
    repeating_key_xor,
)
from krypta.cli import app
from krypta.scoring import Language

runner = CliRunner()

EN_PLAINTEXT = (
    b"Burning 'em, if you ain't quick and nimble\n"
    b"I go crazy when I hear a cymbal\n"
    b"And a high hat with a souped up tempo\n"
    b"I'm on a roll, it's time to go solo"
)

PT_PLAINTEXT = (
    b"A criptoanalise estatistica permite recuperar mensagens cifradas "
    b"comparando a frequencia das letras e dos trigramas com o comportamento "
    b"esperado do idioma portugues mesmo sem conhecer a chave secreta."
)


def test_hamming_distance_cryptopals_vector() -> None:
    assert hamming_distance(b"this is a test", b"wokka wokka!!!") == 37


def test_hamming_distance_mismatched_length_raises() -> None:
    with pytest.raises(ValueError, match="mesmo tamanho"):
        hamming_distance(b"abc", b"ab")


def test_crack_single_byte_xor() -> None:
    secret_key = 0x58
    ciphertext = bytes(b ^ secret_key for b in EN_PLAINTEXT)
    recovered_key, recovered_plain, _score = crack_single_byte_xor(
        ciphertext, lang=Language.EN
    )
    assert recovered_key == secret_key
    assert recovered_plain == EN_PLAINTEXT


def test_crack_repeating_key_xor_english_ice() -> None:
    key = b"ICE"
    ciphertext = repeating_key_xor(EN_PLAINTEXT, key)
    results = crack_repeating_key_xor(
        ciphertext, lang=Language.EN, min_keysize=2, max_keysize=12, top_k=5
    )
    assert results
    best = results[0]
    assert best.key == key
    assert best.plaintext == EN_PLAINTEXT


def test_crack_repeating_key_xor_portuguese() -> None:
    key = b"SEGREDO"
    ciphertext = repeating_key_xor(PT_PLAINTEXT, key)
    results = crack_repeating_key_xor(
        ciphertext, lang=Language.PT, min_keysize=2, max_keysize=15, top_k=5
    )
    assert results
    best = results[0]
    assert best.key == key
    assert best.plaintext == PT_PLAINTEXT


def test_cli_xor_crack_with_base64() -> None:
    key = b"KEY42"
    ciphertext = repeating_key_xor(EN_PLAINTEXT, key)
    encoded = base64.b64encode(ciphertext).decode("ascii")

    result = runner.invoke(
        app,
        ["xor-crack", encoded, "--format", "base64", "--lang", "en", "--top", "3"],
    )
    assert result.exit_code == 0
    assert "KEY42" in result.output
