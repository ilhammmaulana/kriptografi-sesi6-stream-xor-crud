"""
Lapisan akses database MySQL + enkripsi/dekripsi otomatis menggunakan StreamXORCipher.
Seluruh field sensitif disimpan ke MySQL dalam bentuk ciphertext Base64.
"""

import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import pymysql
from pymysql.cursors import DictCursor

from crypto_xor import StreamXORCipher

ENCRYPTED_FIELDS = ("nama_lengkap", "nik", "email", "no_hp", "alamat")


@dataclass
class MySQLConfig:
    host: str = os.getenv("MYSQL_HOST", "127.0.0.1")
    port: int = int(os.getenv("MYSQL_PORT", "3306"))
    user: str = os.getenv("MYSQL_USER", "root")
    password: str = os.getenv("MYSQL_PASSWORD", "root")
    database: str = os.getenv("MYSQL_DATABASE", "kriptografi_crud")


class EncryptedMySQLRepository:
    """Repository CRUD MySQL yang mengenkripsi field sensitif dengan Stream XOR."""

    def __init__(self, cipher: StreamXORCipher, config: Optional[MySQLConfig] = None):
        self.cipher = cipher
        self.config = config or MySQLConfig()

    def _connect(self, use_db: bool = True) -> pymysql.Connection:
        return pymysql.connect(
            host=self.config.host,
            port=self.config.port,
            user=self.config.user,
            password=self.config.password,
            database=self.config.database if use_db else None,
            charset="utf8mb4",
            cursorclass=DictCursor,
            autocommit=False,
        )

    def init_database(self) -> None:
        """Membuat database dan tabel `data_pribadi` apabila belum tersedia."""
        conn = self._connect(use_db=False)
        try:
            with conn.cursor() as cur:
                cur.execute(
                    f"CREATE DATABASE IF NOT EXISTS `{self.config.database}` "
                    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                )
                cur.execute(f"USE `{self.config.database}`")
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS data_pribadi (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        kode_subjek VARCHAR(32) NOT NULL UNIQUE,
                        nama_lengkap_enc TEXT NOT NULL,
                        nik_enc TEXT NOT NULL,
                        email_enc TEXT NOT NULL,
                        no_hp_enc TEXT NOT NULL,
                        alamat_enc TEXT NOT NULL,
                        nonce_hex VARCHAR(32) NOT NULL,
                        created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                            ON UPDATE CURRENT_TIMESTAMP
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                    """
                )
            conn.commit()
        finally:
            conn.close()

    def _encrypt_payload(self, payload: Dict[str, str]) -> Dict[str, str]:
        nonce = self.cipher.generate_nonce()
        encrypted = {"nonce_hex": nonce.hex()}
        for field in ENCRYPTED_FIELDS:
            value = str(payload.get(field, ""))
            cipher_b64, _ = self.cipher.encrypt(value, nonce=nonce, context=field)
            encrypted[f"{field}_enc"] = cipher_b64
        return encrypted

    def _decrypt_row(self, row: Dict[str, Any]) -> Dict[str, Any]:
        nonce_hex = row["nonce_hex"]
        result: Dict[str, Any] = {
            "id": row["id"],
            "kode_subjek": row["kode_subjek"],
            "nonce_hex": nonce_hex,
            "created_at": str(row["created_at"]),
            "updated_at": str(row["updated_at"]),
        }
        for field in ENCRYPTED_FIELDS:
            result[field] = self.cipher.decrypt(
                row[f"{field}_enc"], nonce_hex=nonce_hex, context=field
            )
        return result

    def create(
        self,
        kode_subjek: str,
        nama_lengkap: str,
        nik: str,
        email: str,
        no_hp: str,
        alamat: str,
    ) -> int:
        """CREATE: Enkripsi data dengan Stream XOR lalu simpan ke MySQL."""
        enc = self._encrypt_payload(
            {
                "nama_lengkap": nama_lengkap,
                "nik": nik,
                "email": email,
                "no_hp": no_hp,
                "alamat": alamat,
            }
        )
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO data_pribadi (
                        kode_subjek, nama_lengkap_enc, nik_enc,
                        email_enc, no_hp_enc, alamat_enc, nonce_hex
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        kode_subjek,
                        enc["nama_lengkap_enc"],
                        enc["nik_enc"],
                        enc["email_enc"],
                        enc["no_hp_enc"],
                        enc["alamat_enc"],
                        enc["nonce_hex"],
                    ),
                )
                new_id = cur.lastrowid
            conn.commit()
            return new_id
        finally:
            conn.close()

    def read_all(self, decrypt: bool = True) -> List[Dict[str, Any]]:
        """READ: Mengambil seluruh baris (mode terdekripsi atau ciphertext mentah)."""
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM data_pribadi ORDER BY id ASC")
                rows = cur.fetchall()
            if not decrypt:
                return [dict(r) for r in rows]
            return [self._decrypt_row(r) for r in rows]
        finally:
            conn.close()

    def read_by_id(self, record_id: int, decrypt: bool = True) -> Optional[Dict[str, Any]]:
        """READ BY ID: Mengambil satu baris berdasarkan primary key."""
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM data_pribadi WHERE id = %s", (record_id,))
                row = cur.fetchone()
            if not row:
                return None
            return self._decrypt_row(row) if decrypt else dict(row)
        finally:
            conn.close()

    def update(self, record_id: int, **updates: str) -> bool:
        """
        UPDATE: Membaca data lama, menggabungkan perubahan, lalu mengenkripsi ulang
        seluruh field menggunakan nonce baru sebelum disimpan kembali ke MySQL.
        """
        current = self.read_by_id(record_id, decrypt=True)
        if not current:
            return False

        merged = {field: updates.get(field, current[field]) for field in ENCRYPTED_FIELDS}
        enc = self._encrypt_payload(merged)

        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE data_pribadi
                    SET nama_lengkap_enc = %s,
                        nik_enc = %s,
                        email_enc = %s,
                        no_hp_enc = %s,
                        alamat_enc = %s,
                        nonce_hex = %s
                    WHERE id = %s
                    """,
                    (
                        enc["nama_lengkap_enc"],
                        enc["nik_enc"],
                        enc["email_enc"],
                        enc["no_hp_enc"],
                        enc["alamat_enc"],
                        enc["nonce_hex"],
                        record_id,
                    ),
                )
                affected = cur.rowcount
            conn.commit()
            return affected > 0
        finally:
            conn.close()

    def delete(self, record_id: int) -> bool:
        """DELETE: Menghapus baris berdasarkan ID dari tabel MySQL."""
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM data_pribadi WHERE id = %s", (record_id,))
                affected = cur.rowcount
            conn.commit()
            return affected > 0
        finally:
            conn.close()

    def truncate(self) -> None:
        """Membersihkan seluruh isi tabel (untuk reset simulasi)."""
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute("TRUNCATE TABLE data_pribadi")
            conn.commit()
        finally:
            conn.close()
