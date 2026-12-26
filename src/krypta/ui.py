"""Banner ASCII e menu interativo inicial da CLI do krypta."""

from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from krypta import __version__

BANNER = r"""
     .--.      _                     _
    / .-.\    | | ___ __ _   _ _ __ | |_ __ _
    \ ' /     | |/ / '__| | | | '_ \| __/ _` |
     | |      |   <| |  | |_| | |_) | || (_| |
    /| |\     |_|\_\_|   \__, | .__/ \__\__,_|
   / |_| \               |___/|_|
"""

def render_home(console: Console) -> None:
    """Exibe o banner ASCII e o menu de comandos do krypta."""
    art = Text(BANNER.strip("\n"), style="bold cyan")
    subtitle = Text(
        f"  v{__version__}  •  Criptoanálise estatística para CTFs (EN/PT)",
        style="dim",
    )
    content = Text()
    content.append_text(art)
    content.append("\n\n")
    content.append_text(subtitle)
    console.print(Panel(content, border_style="bright_blue", padding=(1, 2)))

    menu = Table(show_header=True, header_style="bold magenta", border_style="blue", expand=False)
    menu.add_column("Opção", justify="center", style="bold green", width=7)
    menu.add_column("Comando", style="bold cyan", width=16)
    menu.add_column("Descrição", style="white")
    menu.add_row("1", "analyze", "Entropia, IoC, frequências e hipóteses de cifra")
    menu.add_row("2", "xor-crack", "Quebrar XOR com chave repetida (Hamming + χ² + n-gramas)")
    menu.add_row("3", "vigenere-crack", "Quebrar cifra de Vigenère (IoC + χ² + n-gramas)")
    menu.add_row("0", "sair", "Encerrar")
    console.print(menu)
    console.print(
        "[dim]Dica: use [bold]krypta <comando> --help[/bold] para opções avançadas.[/dim]\n"
    )
