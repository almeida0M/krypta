"""Testes de fumaça da CLI do krypta."""

from __future__ import annotations

from typer.testing import CliRunner

from krypta import __version__
from krypta.cli import app

runner = CliRunner()


def test_version_option() -> None:
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert __version__ in result.output


def test_home_banner_and_menu() -> None:
    result = runner.invoke(app, [])
    assert result.exit_code == 0
    assert "analyze" in result.output
    assert "xor-crack" in result.output
    assert "vigenere-crack" in result.output


def test_analyze_cli_runs_on_hex() -> None:
    result = runner.invoke(app, ["analyze", "48656c6c6f", "--format", "hex"])
    assert result.exit_code == 0
    assert "Diagnóstico" in result.output


def test_xor_crack_cli_runs_on_ciphertext() -> None:
    result = runner.invoke(app, ["xor-crack", "1b37373331363f78151b7f2b783431333d78397828372d363c78373e783a393b3736"])
    assert result.exit_code == 0
    assert "Candidatos XOR" in result.output


def test_vigenere_crack_cli_runs_on_text() -> None:
    result = runner.invoke(app, ["vigenere-crack", "LXFOPVEFRNHR", "--format", "text"])
    assert result.exit_code == 0
    assert "Candidatos Vigenère" in result.output
