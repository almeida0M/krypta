"""Utilitários de leitura e decodificação de entradas para bytes puros."""

from __future__ import annotations

import base64
import binascii
import re
from enum import Enum
from pathlib import Path


class InputFormat(str, Enum):
    """Formatos de entrada suportados pela CLI."""

    AUTO = "auto"
    TEXT = "text"
    HEX = "hex"
    BASE64 = "base64"
    RAW = "raw"


_HEX_RE = re.compile(r"^[0-9a-fA-F]+$")
_BASE64_RE = re.compile(r"^[A-Za-z0-9+/]+={0,2}$")


def detect_format(data: str) -> InputFormat:
    """Tenta inferir o formato de uma string (hex, base64 ou texto puro).

    Observação: strings curtas e ambíguas (ex.: ``"cafe"``) podem casar com
    múltiplos formatos; use ``InputFormat`` explícito quando souber a origem.
    """
    cleaned = "".join(data.split())
    if not cleaned:
        return InputFormat.TEXT

    if len(cleaned) % 2 == 0 and _HEX_RE.fullmatch(cleaned):
        return InputFormat.HEX

    if (
        len(cleaned) >= 4
        and len(cleaned) % 4 == 0
        and _BASE64_RE.fullmatch(cleaned)
    ):
        try:
            base64.b64decode(cleaned, validate=True)
            return InputFormat.BASE64
        except (binascii.Error, ValueError):
            pass

    return InputFormat.TEXT


def decode_input(raw_str: str, input_format: InputFormat = InputFormat.AUTO) -> bytes:
    """Converte uma entrada textual em ``bytes`` conforme o formato escolhido."""
    fmt = detect_format(raw_str) if input_format == InputFormat.AUTO else input_format

    if fmt == InputFormat.TEXT:
        return raw_str.encode("utf-8")

    cleaned = "".join(raw_str.split())

    if fmt == InputFormat.HEX:
        try:
            return bytes.fromhex(cleaned)
        except ValueError as exc:
            raise ValueError(f"Entrada hexadecimal inválida: {exc}") from exc

    if fmt == InputFormat.BASE64:
        try:
            return base64.b64decode(cleaned, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise ValueError(f"Entrada base64 inválida: {exc}") from exc

    if fmt == InputFormat.RAW:
        return raw_str.encode("latin-1")

    raise ValueError(f"Formato não suportado: {fmt}")


def load_bytes(
    value: str | None = None,
    file_path: Path | None = None,
    input_format: InputFormat = InputFormat.AUTO,
) -> bytes:
    """Carrega dados de um argumento direto ou de um arquivo, retornando ``bytes``."""
    if file_path is not None:
        raw_bytes = file_path.read_bytes()
        if input_format == InputFormat.RAW:
            return raw_bytes
        try:
            text = raw_bytes.decode("utf-8")
        except UnicodeDecodeError:
            if input_format == InputFormat.AUTO:
                return raw_bytes
            raise ValueError(
                f"Arquivo não é UTF-8 válido para formato '{input_format.value}'. "
                "Use '--format raw' para bytes puros."
            ) from None
        return decode_input(text, input_format=input_format)

    if value is not None:
        return decode_input(value, input_format=input_format)

    raise ValueError("Forneça uma entrada direta ou um caminho de arquivo (--file).")
