"""Ataque de criptoanálise contra XOR com chave repetida (estilo Cryptopals)."""

from __future__ import annotations

from dataclasses import dataclass

from krypta.scoring import Language, chi_squared_bytes_score, ngram_log_score


@dataclass(frozen=True, slots=True)
class XorResult:
    """Candidato retornado pela quebra de XOR com chave repetida."""

    key: bytes
    plaintext: bytes
    keysize: int
    chi_squared: float
    ngram_score: float


def hamming_distance(a: bytes, b: bytes) -> int:
    """Calcula a distância de Hamming (em bits) entre duas sequências de mesmo tamanho."""
    if len(a) != len(b):
        raise ValueError(
            f"Sequências devem ter o mesmo tamanho ({len(a)} != {len(b)})."
        )
    return sum((x ^ y).bit_count() for x, y in zip(a, b, strict=True))


def repeating_key_xor(data: bytes, key: bytes) -> bytes:
    """Aplica XOR com chave repetida a ``data`` (serve para cifrar e decifrar)."""
    if not key:
        raise ValueError("A chave não pode ser vazia.")
    key_len = len(key)
    return bytes(b ^ key[i % key_len] for i, b in enumerate(data))


def estimate_key_sizes(
    ciphertext: bytes,
    min_keysize: int = 2,
    max_keysize: int = 40,
    top_k: int = 5,
    max_blocks: int = 8,
) -> list[tuple[int, float]]:
    """Estima os tamanhos de chave mais prováveis pela distância de Hamming normalizada.

    Retorna uma lista de ``(keysize, distancia_normalizada)`` ordenada do menor
    (mais provável) para o maior.
    """
    if min_keysize < 1:
        raise ValueError("min_keysize deve ser >= 1.")

    upper = min(max_keysize, len(ciphertext) // 2)
    if upper < min_keysize:
        return []

    scored: list[tuple[int, float]] = []
    for keysize in range(min_keysize, upper + 1):
        blocks = [
            ciphertext[i : i + keysize]
            for i in range(0, min(len(ciphertext), max_blocks * keysize), keysize)
            if len(ciphertext[i : i + keysize]) == keysize
        ]
        if len(blocks) < 2:
            continue

        distances = [
            hamming_distance(blocks[i], blocks[i + 1]) / keysize
            for i in range(len(blocks) - 1)
        ]
        avg_distance = sum(distances) / len(distances)
        scored.append((keysize, avg_distance))

    scored.sort(key=lambda item: item[1])
    return scored[:top_k]


def crack_single_byte_xor(
    column: bytes,
    lang: Language = Language.EN,
) -> tuple[int, bytes, float]:
    """Testa todas as 256 chaves de 1 byte e retorna ``(key_byte, plaintext, chi2)``."""
    best_key = 0
    best_plain = b""
    best_score = float("inf")

    for key_byte in range(256):
        candidate = bytes(b ^ key_byte for b in column)
        score = chi_squared_bytes_score(candidate, lang=lang)
        if score < best_score:
            best_score = score
            best_key = key_byte
            best_plain = candidate

    return best_key, best_plain, best_score


def _minimal_key_period(key: bytes) -> bytes:
    """Reduz chaves repetidas (ex.: ``b'SEGREDOSEGREDO'``) ao menor período (``b'SEGREDO'``)."""
    n = len(key)
    for period in range(1, n // 2 + 1):
        if n % period == 0 and key == key[:period] * (n // period):
            return key[:period]
    return key


def crack_repeating_key_xor(
    ciphertext: bytes,
    lang: Language = Language.EN,
    min_keysize: int = 2,
    max_keysize: int = 40,
    top_k: int = 5,
) -> list[XorResult]:
    """Quebra uma cifra XOR com chave repetida sem conhecer a chave.

    1. Estima os melhores tamanhos de chave via distância de Hamming normalizada.
    2. Transpõe o ciphertext em ``keysize`` colunas e quebra cada byte isoladamente.
    3. Recombina os candidatos, reduz períodos repetidos e ranqueia por χ² + n-gramas.
    """
    if not ciphertext:
        raise ValueError("Ciphertext vazio.")

    candidates_ks = estimate_key_sizes(
        ciphertext,
        min_keysize=min_keysize,
        max_keysize=max_keysize,
        top_k=max(top_k, 8),
    )

    seen_keys: set[bytes] = set()
    results: list[XorResult] = []
    for keysize, _dist in candidates_ks:
        key_bytes = bytearray()
        for offset in range(keysize):
            column = ciphertext[offset::keysize]
            key_byte, _plain, _score = crack_single_byte_xor(column, lang=lang)
            key_bytes.append(key_byte)

        key = _minimal_key_period(bytes(key_bytes))
        if key in seen_keys:
            continue
        seen_keys.add(key)

        plaintext = repeating_key_xor(ciphertext, key)
        chi2 = chi_squared_bytes_score(plaintext, lang=lang)
        ng = ngram_log_score(plaintext.decode("latin-1"), lang=lang, n=3, average=True)
        results.append(
            XorResult(
                key=key,
                plaintext=plaintext,
                keysize=len(key),
                chi_squared=chi2,
                ngram_score=ng,
            )
        )

    # Ordena: prioriza maior ngram_score (média por trigrama) entre textos com
    # boa qualidade ASCII/frequência, evitando overfitting de múltiplos do período.
    results.sort(key=lambda r: (r.chi_squared == float("inf"), -r.ngram_score, r.chi_squared, r.keysize))
    return results
