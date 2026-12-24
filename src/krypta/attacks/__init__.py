"""Implementações de ataques criptoanalíticos (Fases 3 e 4)."""

from krypta.attacks.analyze import (
    CipherAnalysis,
    analyze_ciphertext,
    shannon_entropy,
    top_byte_frequencies,
)
from krypta.attacks.vigenere import (
    VigenereResult,
    crack_vigenere,
    estimate_vigenere_key_lengths,
    index_of_coincidence,
    vigenere_decrypt,
    vigenere_encrypt,
)
from krypta.attacks.xor import (
    XorResult,
    crack_repeating_key_xor,
    crack_single_byte_xor,
    estimate_key_sizes,
    hamming_distance,
    repeating_key_xor,
)

__all__ = [
    "CipherAnalysis",
    "VigenereResult",
    "XorResult",
    "analyze_ciphertext",
    "crack_repeating_key_xor",
    "crack_single_byte_xor",
    "crack_vigenere",
    "estimate_key_sizes",
    "estimate_vigenere_key_lengths",
    "hamming_distance",
    "index_of_coincidence",
    "repeating_key_xor",
    "shannon_entropy",
    "top_byte_frequencies",
    "vigenere_decrypt",
    "vigenere_encrypt",
]
