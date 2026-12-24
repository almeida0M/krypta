"""Benchmark de taxa de acerto e tempo médio (ms) do krypta."""

from __future__ import annotations

import time
from dataclasses import dataclass

from krypta.attacks import (
    crack_repeating_key_xor,
    crack_vigenere,
    repeating_key_xor,
    vigenere_encrypt,
)
from krypta.scoring import Language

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


@dataclass(frozen=True, slots=True)
class CaseResult:
    attack: str
    lang: str
    expected_key: str
    recovered_key: str
    ok: bool
    elapsed_ms: float


def run_all() -> list[CaseResult]:
    results: list[CaseResult] = []

    xor_cases: list[tuple[Language, str, bytes]] = [
        (Language.EN, EN_TEXT, b"ICE"),
        (Language.EN, EN_TEXT, b"KEY42"),
        (Language.EN, EN_TEXT, b"SECRET"),
        (Language.PT, PT_TEXT, b"CHAVE"),
        (Language.PT, PT_TEXT, b"SEGREDO"),
    ]
    for lang, text, key in xor_cases:
        ct = repeating_key_xor(text.encode("ascii"), key)
        t0 = time.perf_counter()
        candidates = crack_repeating_key_xor(ct, lang=lang, min_keysize=2, max_keysize=16, top_k=5)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        best_key = candidates[0].key if candidates else b""
        results.append(
            CaseResult(
                attack="xor-crack",
                lang=lang.value,
                expected_key=key.decode("latin-1"),
                recovered_key=best_key.decode("latin-1"),
                ok=best_key == key,
                elapsed_ms=elapsed_ms,
            )
        )

    vig_cases: list[tuple[Language, str, str]] = [
        (Language.EN, EN_TEXT, "lemon"),
        (Language.EN, EN_TEXT, "secret"),
        (Language.EN, EN_TEXT, "crypto"),
        (Language.PT, PT_TEXT, "chave"),
        (Language.PT, PT_TEXT, "segredo"),
    ]
    for lang, text, key in vig_cases:
        ct = vigenere_encrypt(text, key)
        t0 = time.perf_counter()
        candidates = crack_vigenere(ct, lang=lang, min_len=2, max_len=14, top_k=5)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        best_key = candidates[0].key if candidates else ""
        results.append(
            CaseResult(
                attack="vigenere-crack",
                lang=lang.value,
                expected_key=key,
                recovered_key=best_key,
                ok=best_key == key,
                elapsed_ms=elapsed_ms,
            )
        )

    return results


def main() -> None:
    results = run_all()
    print(f"{'Ataque':<16} {'Lang':<5} {'Esperada':<10} {'Obtida':<12} {'OK':<4} {'Tempo (ms)':>10}")
    print("-" * 62)
    for r in results:
        status = "SIM" if r.ok else "NAO"
        print(
            f"{r.attack:<16} {r.lang:<5} {r.expected_key:<10} "
            f"{r.recovered_key:<12} {status:<4} {r.elapsed_ms:>10.2f}"
        )

    print("-" * 62)
    for attack in ("xor-crack", "vigenere-crack"):
        subset = [r for r in results if r.attack == attack]
        hits = sum(1 for r in subset if r.ok)
        mean_ms = sum(r.elapsed_ms for r in subset) / len(subset)
        print(
            f"{attack:<16} -> acerto: {hits}/{len(subset)} "
            f"({hits / len(subset) * 100:.0f}%), tempo médio: {mean_ms:.2f} ms"
        )


if __name__ == "__main__":
    main()
