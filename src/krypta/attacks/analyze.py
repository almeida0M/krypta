"""Análise exploratória e diagnóstico estatístico de textos cifrados para CTF."""

from __future__ import annotations

import math
import string
from collections import Counter
from dataclasses import dataclass

from krypta.attacks.vigenere import index_of_coincidence
from krypta.scoring import Language, chi_squared_score

_PRINTABLE_BYTES = set(string.printable.encode("ascii"))
_LETTER_BYTES = set(string.ascii_letters.encode("ascii"))


@dataclass(frozen=True, slots=True)
class CipherAnalysis:
    """Resumo estatístico de um payload em bytes."""

    length: int
    entropy: float
    ioc: float
    printable_ratio: float
    letter_ratio: float
    likely_language: Language | None
    top_bytes: list[tuple[int, int, float]]
    hypotheses: list[str]


def shannon_entropy(data: bytes) -> float:
    """Calcula a entropia de Shannon em bits por byte (0.0 a 8.0)."""
    if not data:
        return 0.0
    n = len(data)
    counts = Counter(data)
    return -sum((count / n) * math.log2(count / n) for count in counts.values())


def top_byte_frequencies(
    data: bytes,
    limit: int = 8,
) -> list[tuple[int, int, float]]:
    """Retorna os ``limit`` bytes mais frequentes como ``(byte, contagem, percentual)``."""
    if not data:
        return []
    n = len(data)
    counts = Counter(data)
    return [
        (byte, count, (count / n) * 100.0)
        for byte, count in counts.most_common(limit)
    ]


def analyze_ciphertext(data: bytes) -> CipherAnalysis:
    """Gera estatísticas e hipóteses de cifra para triagem rápida em CTFs."""
    if not data:
        return CipherAnalysis(
            length=0,
            entropy=0.0,
            ioc=0.0,
            printable_ratio=0.0,
            letter_ratio=0.0,
            likely_language=None,
            top_bytes=[],
            hypotheses=["Entrada vazia."],
        )

    length = len(data)
    entropy = shannon_entropy(data)
    printable_ratio = sum(1 for b in data if b in _PRINTABLE_BYTES) / length
    letter_ratio = sum(1 for b in data if b in _LETTER_BYTES) / length
    text = data.decode("latin-1")
    ioc = index_of_coincidence(text)

    likely_lang: Language | None = None
    if letter_ratio >= 0.4:
        chi_en = chi_squared_score(text, Language.EN)
        chi_pt = chi_squared_score(text, Language.PT)
        if chi_en != float("inf") or chi_pt != float("inf"):
            likely_lang = Language.EN if chi_en <= chi_pt else Language.PT

    hypotheses: list[str] = []
    if entropy >= 7.5:
        hypotheses.append(
            "Entropia muito alta (≥ 7.5 bits/byte): provável cifra moderna (AES/ChaCha), compressão ou bytes aleatórios."
        )
    elif printable_ratio < 0.75:
        hypotheses.append(
            "Muitos bytes não imprimíveis: provável XOR com chave repetida (tente `krypta xor-crack`), cifra de fluxo binária ou encoding não detectado."
        )

    if letter_ratio >= 0.6:
        if ioc >= 0.060:
            hypotheses.append(
                "IoC alto (≥ 0.060): provável texto plano, cifra de César ou substituição monoalfabética."
            )
        elif 0.036 <= ioc < 0.060:
            hypotheses.append(
                "IoC intermediário/baixo em texto alfabético: forte candidato a cifra polialfabética como Vigenère (tente `krypta vigenere-crack`)."
            )

    if not hypotheses:
        hypotheses.append(
            "Perfil misto: verifique o encoding (--format hex/base64/raw) e teste `xor-crack` ou `vigenere-crack`."
        )

    return CipherAnalysis(
        length=length,
        entropy=entropy,
        ioc=ioc,
        printable_ratio=printable_ratio,
        letter_ratio=letter_ratio,
        likely_language=likely_lang,
        top_bytes=top_byte_frequencies(data),
        hypotheses=hypotheses,
    )
