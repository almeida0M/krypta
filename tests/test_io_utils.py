"""Testes unitários para detecção e decodificação de entradas."""

from __future__ import annotations

from pathlib import Path

import pytest

from krypta.io_utils import InputFormat, decode_input, detect_format, load_bytes


def test_detect_format_hex() -> None:
    assert detect_format("48656c6c6f") == InputFormat.HEX


def test_detect_format_base64() -> None:
    assert detect_format("SGVsbG8=") == InputFormat.BASE64


def test_detect_format_text() -> None:
    assert detect_format("ola mundo!") == InputFormat.TEXT


def test_decode_input_hex_with_whitespace() -> None:
    assert decode_input("48 65 6c 6c 6f", InputFormat.HEX) == b"Hello"


def test_decode_input_base64() -> None:
    assert decode_input("SGVsbG8=", InputFormat.BASE64) == b"Hello"


def test_decode_input_invalid_hex_raises() -> None:
    with pytest.raises(ValueError, match="hexadecimal"):
        decode_input("zzzz", InputFormat.HEX)


def test_load_bytes_raw_file(tmp_path: Path) -> None:
    raw = bytes([0x00, 0xFF, 0x10, 0xAB])
    target = tmp_path / "cipher.bin"
    target.write_bytes(raw)
    assert load_bytes(file_path=target, input_format=InputFormat.RAW) == raw
    assert load_bytes(file_path=target, input_format=InputFormat.AUTO) == raw


def test_load_bytes_missing_input_raises() -> None:
    with pytest.raises(ValueError, match="Forneça"):
        load_bytes()
