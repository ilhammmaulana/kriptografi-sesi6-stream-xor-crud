# Aplikasi Simulasi CRUD MySQL dengan Kriptografi Simetris Stream XOR

**Mata Kuliah**: Kriptografi dan Steganografi (`IF505`) - Sesi 6 (Implementasi Kriptografi untuk Pelindungan Data Pribadi)  
**Mahasiswa**: Ilham Maulana (NIM: `240401010216`)  
**Program Studi**: PJJ Informatika, Universitas Siber Asia (UNSIA)

---

## 1. Deskripsi & Penjelasan Konsep

Aplikasi ini mensimulasikan operasi **CRUD (Create, Read, Update, Delete)** pada database **MySQL** dengan menerapkan **kriptografi simetris Stream XOR** untuk melindungi data pribadi sensitif (nama lengkap, NIK, email, nomor HP, dan alamat) sebelum disimpan ke dalam database (*encryption at rest*), selaras dengan konsep pelindungan data pribadi pada **UU No. 27 Tahun 2022 (UU PDP)**.

### Cara Kerja Stream XOR pada Aplikasi
1. **Kunci Simetris & Nonce Unik Per Record**:
   - Aplikasi menggunakan satu kunci simetris (`XOR_SECRET_KEY`) yang di-hash dengan `SHA-256` menjadi kunci 256-bit.
   - Setiap kali operasi **Create** atau **Update** dijalankan, sistem membangkitkan **nonce acak 16-byte (128-bit)** menggunakan `os.urandom(16)`.
2. **Pembangkitan Keystream (Counter-Mode)**:
   - Keystream sepanjang byte plaintext diturunkan secara deterministik dari `SHA-256(key_bytes || nonce || field_context || block_counter)`.
   - Penggunaan nonce unik dan *field context* memastikan dua record dengan plaintext yang identik tetap menghasilkan **ciphertext yang berbeda** di database.
3. **Operasi Bitwise Stream XOR**:
   - **Enkripsi**: `C[i] = P[i] XOR Keystream[i]`, lalu disimpan ke MySQL dalam format Base64 bersama `nonce_hex`.
   - **Dekripsi**: Karena XOR bersifat involutif (`(P ^ K) ^ K = P`), dekripsi dilakukan dengan membangkitkan keystream yang sama dari `(secret_key, nonce_hex, field_context)` lalu meng-XOR kembali dengan byte ciphertext.

---

## 2. Struktur File Proyek

| File | Fungsi |
| :--- | :--- |
| `crypto_xor.py` | Implementasi kelas `StreamXORCipher` (enkripsi, dekripsi, pembangkitan nonce & keystream, serta trace bitwise XOR). |
| `db.py` | Kelas `EncryptedMySQLRepository` untuk koneksi MySQL dan operasi CRUD terenkripsi. |
| `app.py` | Entrypoint CLI untuk menjalankan simulasi otomatis (`--simulate`) maupun menu CRUD interaktif. |
| `schema.sql` | Skrip DDL MySQL untuk membuat database `kriptografi_crud` dan tabel `data_pribadi`. |
| `dump_kriptografi_crud.sql` | File hasil `mysqldump` berisi struktur tabel serta data sampel terenkripsi Stream XOR. |
| `test_crud_xor.py` | Unit & integration test untuk memverifikasi enkripsi-dekripsi Stream XOR dan siklus CRUD MySQL. |
| `requirements.txt` | Daftar dependensi Python (`PyMySQL`). |

---

## 3. Panduan Menjalankan Aplikasi

### Prasyarat
- Python 3.10+
- MySQL Server 8.0+ (atau Docker container MySQL aktif di port `3306`)

### Langkah 1: Instalasi Dependensi
```bash
pip install -r requirements.txt
```

### Langkah 2: Konfigurasi Environment (Opsional)
Atur variabel lingkungan atau salin `.env.example`:
```bash
export MYSQL_HOST=127.0.0.1
export MYSQL_PORT=3306
export MYSQL_USER=root
export MYSQL_PASSWORD=root
export MYSQL_DATABASE=kriptografi_crud
export XOR_SECRET_KEY=unsia-kriptografi-sesi6-secret
```

### Langkah 3: Import Dump Database (Opsional)
Aplikasi akan otomatis membuat database/tabel saat dijalankan, atau Anda dapat langsung me-restore dump MySQL yang disertakan:
```bash
mysql -h 127.0.0.1 -u root -proot < dump_kriptografi_crud.sql
```

### Langkah 4: Jalankan Simulasi CRUD Otomatis
```bash
python app.py --simulate
```
Perintah ini akan mengeksekusi secara berurutan:
1. Trace bitwise Stream XOR.
2. **CREATE**: Menyisipkan 3 record data pribadi terenkripsi ke MySQL.
3. **READ**: Menampilkan ciphertext mentah di MySQL dan hasil dekripsi Stream XOR.
4. **UPDATE**: Mengubah alamat & nomor HP dengan membangkitkan nonce baru dan re-enkripsi.
5. **DELETE**: Menghapus 1 record dan menampilkan kondisi akhir tabel.

### Langkah 5: Jalankan Mode Menu Interaktif
```bash
python app.py
```

### Langkah 6: Jalankan Unit Test
```bash
python -m unittest test_crud_xor.py -v
```
