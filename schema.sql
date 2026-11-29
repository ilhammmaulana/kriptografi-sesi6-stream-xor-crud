-- Skema Database MySQL untuk Simulasi CRUD Terenkripsi Stream XOR
-- Konteks: Pelindungan Data Pribadi (UU PDP No. 27 Tahun 2022)

CREATE DATABASE IF NOT EXISTS kriptografi_crud
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE kriptografi_crud;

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
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
