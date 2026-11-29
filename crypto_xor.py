"""
Implementasi Kriptografi Simetris Stream XOR (Counter-Mode Keystream).
Setiap byte plaintext di-XOR dengan keystream yang diturunkan dari
(secret_key, nonce_unik, context, counter) menggunakan SHA-256.
"""

import base64
import hashlib
import os
from typing import Dict, Optional, Tuple


class StreamXORCipher:
    """Symmetric Stream XOR cipher with per-record nonce and counter-mode keystream."""

    def __init__(self, secret_key: str):
        if not secret_key:
            raise ValueError("secret_key tidak boleh kosong.")
        self.key_bytes = hashlib.sha256(secret_key.encode("utf-8")).digest()

    @staticmethod
    def generate_nonce(length: int = 16) -> bytes:
        """Menghasilkan nonce acak kriptografis (default 16 byte / 128-bit)."""
        return os.urandom(length)

    def _generate_keystream(self, nonce: bytes, length: int, context: str = "") -> bytes:
        """
        Menghasilkan keystream sepanjang `length` byte secara deterministik
        dari (key_bytes, nonce, context, block_counter).
        """
        stream = bytearray()
        counter = 0
        ctx_bytes = context.encode("utf-8")
        while len(stream) < length:
            block_input = (
                self.key_bytes
                + nonce
                + ctx_bytes
                + counter.to_bytes(4, byteorder="big")
            )
            stream.extend(hashlib.sha256(block_input).digest())
            counter += 1
        return bytes(stream[:length])

    @staticmethod
    def xor_bytes(data: bytes, keystream: bytes) -> bytes:
        """Operasi inti Stream XOR: setiap byte data di-XOR dengan byte keystream."""
        return bytes(b ^ k for b, k in zip(data, keystream))

    def encrypt(
        self,
        plaintext: str,
        nonce: Optional[bytes] = None,
        context: str = "",
    ) -> Tuple[str, str]:
        """
        Mengenkripsi string UTF-8 menjadi (ciphertext_base64, nonce_hex).
        """
        if nonce is None:
            nonce = self.generate_nonce()
        raw = plaintext.encode("utf-8")
        keystream = self._generate_keystream(nonce, len(raw), context=context)
        cipher_bytes = self.xor_bytes(raw, keystream)
        return base64.b64encode(cipher_bytes).decode("ascii"), nonce.hex()

    def decrypt(self, ciphertext_b64: str, nonce_hex: str, context: str = "") -> str:
        """
        Mendekripsi ciphertext Base64 menggunakan kunci simetris dan nonce_hex yang sama.
        Karena XOR bersifat involutif ((P ^ K) ^ K = P), proses dekripsi identik.
        """
        nonce = bytes.fromhex(nonce_hex)
        cipher_bytes = base64.b64decode(ciphertext_b64.encode("ascii"))
        keystream = self._generate_keystream(nonce, len(cipher_bytes), context=context)
        plain_bytes = self.xor_bytes(cipher_bytes, keystream)
        return plain_bytes.decode("utf-8")

    def explain_xor_trace(self, plaintext: str, context: str = "demo") -> Dict[str, str]:
        """Menghasilkan jejak langkah bitwise Stream XOR untuk keperluan simulasi."""
        nonce = self.generate_nonce(8)
        raw = plaintext.encode("utf-8")
        keystream = self._generate_keystream(nonce, len(raw), context=context)
        cipher_bytes = self.xor_bytes(raw, keystream)
        decrypted_bytes = self.xor_bytes(cipher_bytes, keystream)
        return {
            "plaintext": plaintext,
            "nonce_hex": nonce.hex(),
            "plaintext_hex": raw.hex(" "),
            "keystream_hex": keystream.hex(" "),
            "ciphertext_hex": cipher_bytes.hex(" "),
            "ciphertext_b64": base64.b64encode(cipher_bytes).decode("ascii"),
            "decrypted_text": decrypted_bytes.decode("utf-8"),
        }
