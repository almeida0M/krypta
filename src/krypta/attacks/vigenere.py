"""Ataque de criptoanálise contra a cifra de Vigenère via Índice de Coincidência (IoC)."""

from __future__ import annotations

import string
from collections import Counter
from dataclasses import dataclass

from krypta.scoring import Language, chi_squared_score, ngram_log_score, normalize_letters

TARGET_IOC: dict[Language, float] = {
    Language.EN: 0.0667,
    Language.PT: 0.0745,
}

_ALPHA = string.ascii_lowercase


@dataclass(frozen=True, slots=True)
class VigenereResult:
    """Candidato retornado pela quebra da cifra de Vigenère."""

    key: str
    plaintext: str
    key_length: int
    avg_ioc: float
    chi_squared: float
    ngram_score: float


def index_of_coincidence(text: str) -> float:
    """Calcula o Índice de Coincidência (IoC) sobre as letras ASCII ``a-z`` de ``text``.

    Fórmula: ``sum(c_i * (c_i - 1)) / (N * (N - 1))``.
    """
    letters = normalize_letters(text)
    n = len(letters)
    if n < 2:
        return 0.0
    counts = Counter(letters)
    numerator = sum(count * (count - 1) for count in counts.values())
    return numerator / (n * (n - 1))


def vigenere_encrypt(plaintext: str, key: str) -> str:
    """Cifra ``plaintext`` com Vigenère usando ``key`` (preserva maiúsculas/pontuação)."""
    clean_key = normalize_letters(key)
    if not clean_key:
        raise ValueError("A chave de Vigenère deve conter ao menos uma letra ASCII.")

    out: list[str] = []
    key_idx = 0
    for ch in plaintext:
        lower = ch.lower()
        if lower in _ALPHA:
            shift = ord(clean_key[key_idx % len(clean_key)]) - ord("a")
            shifted = chr((ord(lower) - ord("a") + shift) % 26 + ord("a"))
            out.append(shifted.upper() if ch.isupper() else shifted)
            key_idx += 1
        else:
            out.append(ch)
    return "".join(out)


def vigenere_decrypt(ciphertext: str, key: str) -> str:
    """Decifra ``ciphertext`` com Vigenère usando ``key`` (preserva maiúsculas/pontuação)."""
    clean_key = normalize_letters(key)
    if not clean_key:
        raise ValueError("A chave de Vigenère deve conter ao menos uma letra ASCII.")

    out: list[str] = []
    key_idx = 0
    for ch in ciphertext:
        lower = ch.lower()
        if lower in _ALPHA:
            shift = ord(clean_key[key_idx % len(clean_key)]) - ord("a")
            shifted = chr((ord(lower) - ord("a") - shift) % 26 + ord("a"))
            out.append(shifted.upper() if ch.isupper() else shifted)
            key_idx += 1
        else:
            out.append(ch)
    return "".join(out)


def estimate_vigenere_key_lengths(
    ciphertext: str,
    lang: Language = Language.EN,
    min_len: int = 1,
    max_len: int = 20,
    top_k: int = 5,
) -> list[tuple[int, float]]:
    """Estima os comprimentos de chave mais prováveis pelo IoC médio das colunas."""
    letters = normalize_letters(ciphertext)
    if len(letters) < 2:
        return []

    upper = min(max_len, max(min_len, len(letters) // 2))
    target = TARGET_IOC[lang]

    candidates: list[tuple[int, float]] = []
    for length in range(min_len, upper + 1):
        col_iocs = [index_of_coincidence(letters[i::length]) for i in range(length)]
        avg_ioc = sum(col_iocs) / len(col_iocs)
        candidates.append((length, avg_ioc))

    # Prioriza IoC mais próximo do idioma alvo (com leve bônus para IoC >= target).
    candidates.sort(key=lambda item: abs(item[1] - target))
    return candidates[:top_k]


def _crack_caesar_shift(column: str, lang: Language) -> tuple[str, float]:
    """Encontra o deslocamento de César (letra da chave) que minimiza χ²."""
    best_shift = 0
    best_score = float("inf")

    for shift in range(26):
        shifted = "".join(
            chr((ord(ch) - ord("a") - shift) % 26 + ord("a")) for ch in column
        )
        score = chi_squared_score(shifted, lang=lang)
        if score < best_score:
            best_score = score
            best_shift = shift

    return chr(ord("a") + best_shift), best_score


def _minimal_str_period(key: str) -> str:
    """Reduz chaves repetidas (ex.: ``'chavechave'``) ao menor período (``'chave'``)."""
    n = len(key)
    for period in range(1, n // 2 + 1):
        if n % period == 0 and key == key[:period] * (n // period):
            return key[:period]
    return key


def crack_vigenere(
    ciphertext: str,
    lang: Language = Language.EN,
    min_len: int = 1,
    max_len: int = 20,
    top_k: int = 5,
) -> list[VigenereResult]:
    """Quebra a cifra de Vigenère sem conhecer a chave via IoC + χ² + n-gramas."""
    letters = normalize_letters(ciphertext)
    if len(letters) < 4:
        return []

    key_len_candidates = estimate_vigenere_key_lengths(
        letters,
        lang=lang,
        min_len=min_len,
        max_len=max_len,
        top_k=max(top_k, 8),
    )

    seen_keys: set[str] = set()
    results: list[VigenereResult] = []
    for length, avg_ioc in key_len_candidates:
        recovered_chars = [
            _crack_caesar_shift(letters[i::length], lang=lang)[0]
            for i in range(length)
        ]
        key = _minimal_str_period("".join(recovered_chars))
        if key in seen_keys:
            continue
        seen_keys.add(key)

        plaintext = vigenere_decrypt(ciphertext, key)
        chi2 = chi_squared_score(plaintext, lang=lang)
        ng = ngram_log_score(plaintext, lang=lang, n=3, average=True)
        results.append(
            VigenereResult(
                key=key,
                plaintext=plaintext,
                key_length=len(key),
                avg_ioc=avg_ioc,
                chi_squared=chi2,
                ngram_score=ng,
            )
        )

    results.sort(key=lambda r: (r.chi_squared == float("inf"), -r.ngram_score, r.chi_squared, r.key_length))
    return results
