"""Interface de linha de comando (Typer) do krypta."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from krypta import __version__
from krypta.attacks.analyze import analyze_ciphertext
from krypta.attacks.vigenere import crack_vigenere
from krypta.attacks.xor import crack_repeating_key_xor
from krypta.io_utils import InputFormat, load_bytes
from krypta.scoring import Language
from krypta.ui import render_home

app = typer.Typer(
    name="krypta",
    help="CLI modular de criptoanálise estatística para cifras clássicas e CTFs.",
)
console = Console()


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(f"krypta {__version__}")
        raise typer.Exit()


def _run_interactive_menu() -> None:
    """Loop simples do menu inicial quando `krypta` é chamado sem argumentos em um TTY."""
    while True:
        choice = typer.prompt("Escolha uma opção [1/2/3/0]", default="0").strip()
        if choice == "0":
            return

        if choice not in {"1", "2", "3"}:
            console.print("[yellow]Opção inválida. Digite 1, 2, 3 ou 0.[/yellow]")
            continue

        raw_value = typer.prompt("Cole o texto cifrado (ou deixe vazio para usar --file)").strip()
        file_path: Path | None = None
        if not raw_value:
            path_str = typer.prompt("Caminho do arquivo").strip()
            file_path = Path(path_str)

        fmt_str = typer.prompt("Formato [auto/text/hex/base64/raw]", default="auto").strip().lower()
        try:
            fmt = InputFormat(fmt_str)
        except ValueError:
            console.print(f"[red]Formato inválido: {fmt_str}[/red]")
            continue

        if choice == "1":
            analyze(data=raw_value or None, file=file_path, input_format=fmt)
        elif choice == "2":
            lang_str = typer.prompt("Idioma [en/pt]", default="en").strip().lower()
            xor_crack(
                data=raw_value or None,
                file=file_path,
                input_format=fmt,
                lang=Language(lang_str) if lang_str in {"en", "pt"} else Language.EN,
            )
        elif choice == "3":
            lang_str = typer.prompt("Idioma [en/pt]", default="en").strip().lower()
            vigenere_crack(
                data=raw_value or None,
                file=file_path,
                input_format=fmt,
                lang=Language(lang_str) if lang_str in {"en", "pt"} else Language.EN,
            )

        console.print()


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    version: Annotated[
        bool,
        typer.Option(
            "--version",
            "-v",
            help="Exibe a versão do krypta.",
            callback=_version_callback,
            is_eager=True,
        ),
    ] = False,
) -> None:
    """Ponto de entrada global."""
    if ctx.invoked_subcommand is None:
        render_home(console)
        if sys.stdin.isatty():
            _run_interactive_menu()


@app.command()
def analyze(
    data: Annotated[str | None, typer.Argument(help="Texto cifrado (ou use --file).")] = None,
    file: Annotated[Path | None, typer.Option("--file", "-f", help="Arquivo de entrada.")] = None,
    input_format: Annotated[
        InputFormat,
        typer.Option("--format", help="Formato de entrada."),
    ] = InputFormat.AUTO,
) -> None:
    """Análise exploratória de texto cifrado (entropia, IoC, frequências e hipóteses)."""
    payload = load_bytes(value=data, file_path=file, input_format=input_format)
    report = analyze_ciphertext(payload)

    summary = (
        f"[bold]Tamanho:[/bold] {report.length} bytes\n"
        f"[bold]Entropia de Shannon:[/bold] {report.entropy:.3f} bits/byte (máx. 8.000)\n"
        f"[bold]Índice de Coincidência (IoC):[/bold] {report.ioc:.4f}\n"
        f"[bold]ASCII imprimível:[/bold] {report.printable_ratio * 100:.1f}%\n"
        f"[bold]Letras ASCII (a-z):[/bold] {report.letter_ratio * 100:.1f}%\n"
        f"[bold]Idioma mais próximo (χ²):[/bold] "
        f"{report.likely_language.value if report.likely_language else 'indeterminado'}"
    )
    console.print(Panel(summary, title="krypta analyze — Diagnóstico"))

    if report.top_bytes:
        freq_table = Table(title="Bytes mais frequentes")
        freq_table.add_column("Hex", style="cyan")
        freq_table.add_column("Char", justify="center")
        freq_table.add_column("Contagem", justify="right")
        freq_table.add_column("Freq.", justify="right")
        for byte, count, pct in report.top_bytes:
            ch = chr(byte) if 32 <= byte <= 126 else "·"
            freq_table.add_row(f"0x{byte:02x}", repr(ch), str(count), f"{pct:.2f}%")
        console.print(freq_table)

    hyp_text = "\n".join(f"• {h}" for h in report.hypotheses)
    console.print(Panel(hyp_text, title="Hipóteses"))


@app.command("xor-crack")
def xor_crack(
    data: Annotated[str | None, typer.Argument(help="Texto cifrado (ou use --file).")] = None,
    file: Annotated[Path | None, typer.Option("--file", "-f", help="Arquivo de entrada.")] = None,
    input_format: Annotated[
        InputFormat,
        typer.Option("--format", help="Formato de entrada."),
    ] = InputFormat.AUTO,
    lang: Annotated[
        Language,
        typer.Option("--lang", "-l", help="Idioma esperado do texto plano."),
    ] = Language.EN,
    min_keysize: Annotated[
        int,
        typer.Option("--min-keysize", help="Tamanho mínimo de chave a testar."),
    ] = 2,
    max_keysize: Annotated[
        int,
        typer.Option("--max-keysize", help="Tamanho máximo de chave a testar."),
    ] = 40,
    top: Annotated[
        int,
        typer.Option("--top", "-k", help="Quantidade de candidatos exibidos."),
    ] = 3,
) -> None:
    """Quebra XOR com chave repetida via distância de Hamming + χ² + n-gramas."""
    payload = load_bytes(value=data, file_path=file, input_format=input_format)
    results = crack_repeating_key_xor(
        payload,
        lang=lang,
        min_keysize=min_keysize,
        max_keysize=max_keysize,
        top_k=max(top, 5),
    )

    if not results:
        typer.echo("Não foi possível estimar candidatos de chave para esta entrada.")
        raise typer.Exit(code=1)

    table = Table(title=f"Candidatos XOR ({lang.value})")
    table.add_column("#", justify="right", style="cyan")
    table.add_column("Tam.", justify="right")
    table.add_column("Chave", style="green")
    table.add_column("χ²", justify="right")
    table.add_column("n-gram", justify="right")
    table.add_column("Prévia do texto plano")

    for idx, res in enumerate(results[:top], start=1):
        key_repr = res.key.decode("latin-1")
        preview = res.plaintext[:60].decode("latin-1").replace("\n", "\\n")
        table.add_row(
            str(idx),
            str(res.keysize),
            repr(key_repr),
            f"{res.chi_squared:.2f}",
            f"{res.ngram_score:.3f}",
            preview,
        )

    console.print(table)


@app.command("vigenere-crack")
def vigenere_crack(
    data: Annotated[str | None, typer.Argument(help="Texto cifrado (ou use --file).")] = None,
    file: Annotated[Path | None, typer.Option("--file", "-f", help="Arquivo de entrada.")] = None,
    input_format: Annotated[
        InputFormat,
        typer.Option("--format", help="Formato de entrada."),
    ] = InputFormat.AUTO,
    lang: Annotated[
        Language,
        typer.Option("--lang", "-l", help="Idioma esperado do texto plano."),
    ] = Language.EN,
    min_len: Annotated[
        int,
        typer.Option("--min-len", help="Tamanho mínimo de chave a testar."),
    ] = 1,
    max_len: Annotated[
        int,
        typer.Option("--max-len", help="Tamanho máximo de chave a testar."),
    ] = 20,
    top: Annotated[
        int,
        typer.Option("--top", "-k", help="Quantidade de candidatos exibidos."),
    ] = 3,
) -> None:
    """Quebra a cifra de Vigenère via Índice de Coincidência + χ² + n-gramas."""
    payload = load_bytes(value=data, file_path=file, input_format=input_format)
    text = payload.decode("latin-1")
    results = crack_vigenere(
        text,
        lang=lang,
        min_len=min_len,
        max_len=max_len,
        top_k=max(top, 5),
    )

    if not results:
        typer.echo("Não foi possível estimar candidatos de chave para esta entrada.")
        raise typer.Exit(code=1)

    table = Table(title=f"Candidatos Vigenère ({lang.value})")
    table.add_column("#", justify="right", style="cyan")
    table.add_column("Tam.", justify="right")
    table.add_column("Chave", style="green")
    table.add_column("IoC", justify="right")
    table.add_column("χ²", justify="right")
    table.add_column("n-gram", justify="right")
    table.add_column("Prévia do texto plano")

    for idx, res in enumerate(results[:top], start=1):
        preview = res.plaintext[:60].replace("\n", "\\n")
        table.add_row(
            str(idx),
            str(res.key_length),
            repr(res.key),
            f"{res.avg_ioc:.4f}",
            f"{res.chi_squared:.2f}",
            f"{res.ngram_score:.3f}",
            preview,
        )

    console.print(table)
