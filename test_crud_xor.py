"""Pengujian otomatis Stream XOR Cipher dan MySQL CRUD Repository."""

import unittest

from crypto_xor import StreamXORCipher
from db import EncryptedMySQLRepository, MySQLConfig


class TestStreamXORAndCRUD(unittest.TestCase):
    def setUp(self):
        self.cipher = StreamXORCipher("test-secret-key-2026")
        self.repo = EncryptedMySQLRepository(
            cipher=self.cipher,
            config=MySQLConfig(database="kriptografi_crud"),
        )
        self.repo.init_database()

    def test_encrypt_decrypt_roundtrip(self):
        plaintext = "3275011205010001 - Data Rahasia Mahasiswa"
        ciphertext, nonce_hex = self.cipher.encrypt(plaintext, context="nik")
        self.assertNotEqual(ciphertext, plaintext)
        self.assertEqual(self.cipher.decrypt(ciphertext, nonce_hex, context="nik"), plaintext)

    def test_unique_nonce_produces_different_ciphertext(self):
        c1, n1 = self.cipher.encrypt("Rahasia Sama", context="alamat")
        c2, n2 = self.cipher.encrypt("Rahasia Sama", context="alamat")
        self.assertNotEqual(n1, n2)
        self.assertNotEqual(c1, c2)

    def test_wrong_key_cannot_decrypt_original(self):
        c1, n1 = self.cipher.encrypt("Data Pribadi", context="nama_lengkap")
        wrong_cipher = StreamXORCipher("wrong-key")
        with self.assertRaises((UnicodeDecodeError, AssertionError)):
            decoded = wrong_cipher.decrypt(c1, n1, context="nama_lengkap")
            self.assertEqual(decoded, "Data Pribadi")

    def test_mysql_crud_lifecycle(self):
        self.repo.truncate()
        rid = self.repo.create(
            kode_subjek="TEST-001",
            nama_lengkap="Ilham Test",
            nik="1234567890123456",
            email="test@unsia.ac.id",
            no_hp="081200001111",
            alamat="Jakarta",
        )
        raw = self.repo.read_by_id(rid, decrypt=False)
        dec = self.repo.read_by_id(rid, decrypt=True)
        self.assertNotEqual(raw["nik_enc"], "1234567890123456")
        self.assertEqual(dec["nik"], "1234567890123456")

        old_nonce = raw["nonce_hex"]
        self.assertTrue(self.repo.update(rid, alamat="Bandung"))
        raw_after = self.repo.read_by_id(rid, decrypt=False)
        dec_after = self.repo.read_by_id(rid, decrypt=True)
        self.assertNotEqual(raw_after["nonce_hex"], old_nonce)
        self.assertEqual(dec_after["alamat"], "Bandung")
        self.assertEqual(dec_after["nama_lengkap"], "Ilham Test")

        self.assertTrue(self.repo.delete(rid))
        self.assertIsNone(self.repo.read_by_id(rid))


if __name__ == "__main__":
    unittest.main()
