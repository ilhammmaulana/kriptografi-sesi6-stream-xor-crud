"""
Aplikasi Simulasi CRUD Database MySQL dengan Enkripsi Simetris Stream XOR.
Mendukung mode simulasi otomatis (--simulate) dan mode interaktif CLI.
"""

import argparse
import os
from typing import Dict, List

from crypto_xor import StreamXORCipher
from db import EncryptedMySQLRepository, MySQLConfig


def print_rows(rows: List[Dict], title: str, raw: bool = False) -> None:
    print(f"\n=== {title} ===")
    if not rows:
        print("(Tabel kosong)")
        return
    for r in rows:
        if raw:
            print(
                f"ID={r['id']} | Kode={r['kode_subjek']} | Nonce={r['nonce_hex']}\n"
                f"  nama_enc   : {r['nama_lengkap_enc']}\n"
                f"  nik_enc    : {r['nik_enc']}\n"
                f"  email_enc  : {r['email_enc']}\n"
                f"  no_hp_enc  : {r['no_hp_enc']}\n"
                f"  alamat_enc : {r['alamat_enc']}"
            )
        else:
            print(
                f"ID={r['id']} | Kode={r['kode_subjek']} | Nonce={r['nonce_hex']}\n"
                f"  Nama   : {r['nama_lengkap']}\n"
                f"  NIK    : {r['nik']}\n"
                f"  Email  : {r['email']}\n"
                f"  No HP  : {r['no_hp']}\n"
                f"  Alamat : {r['alamat']}"
            )


def run_simulation(repo: EncryptedMySQLRepository, cipher: StreamXORCipher) -> None:
    print("1. Inisialisasi Database & Reset Tabel Simulasi...")
    repo.init_database()
    repo.truncate()

    print("\n2. Trace Bitwise Stream XOR (Contoh Enkripsi Field):")
    trace = cipher.explain_xor_trace("Ilham Maulana", context="nama_lengkap")
    for k, v in trace.items():
        print(f"  {k:<16}: {v}")

    print("\n3. [CREATE] Menyisipkan 3 data pribadi terenkripsi ke MySQL...")
    id1 = repo.create(
        kode_subjek="MHS-001",
        nama_lengkap="Ilham Maulana",
        nik="3275011205010001",
        email="ilham.maulana@unsia.ac.id",
        no_hp="081234567890",
        alamat="Jakarta Selatan, DKI Jakarta",
    )
    id2 = repo.create(
        kode_subjek="MHS-002",
        nama_lengkap="Rani Kusuma",
        nik="3273022408020004",
        email="rani.kusuma@unsia.ac.id",
        no_hp="081298765432",
        alamat="Bandung, Jawa Barat",
    )
    id3 = repo.create(
        kode_subjek="MHS-003",
        nama_lengkap="Bagas Pratama",
        nik="3578051503000009",
        email="bagas.pratama@unsia.ac.id",
        no_hp="085611223344",
        alamat="Surabaya, Jawa Timur",
    )
    print(f"  Berhasil membuat record ID: {id1}, {id2}, {id3}")

    print_rows(repo.read_all(decrypt=False), "4a. [READ RAW] Data Ciphertext Tersimpan di MySQL", raw=True)
    print_rows(repo.read_all(decrypt=True), "4b. [READ DECRYPTED] Hasil Dekripsi Stream XOR", raw=False)

    print(f"\n5. [UPDATE] Mengubah alamat & no_hp pada ID={id2} (re-enkripsi dengan nonce baru)...")
    repo.update(id2, alamat="Depok, Jawa Barat", no_hp="081355556666")
    updated_raw = repo.read_by_id(id2, decrypt=False)
    updated_dec = repo.read_by_id(id2, decrypt=True)
    print(f"  Nonce Baru : {updated_raw['nonce_hex']}")
    print(f"  Alamat Enc : {updated_raw['alamat_enc']}")
    print(f"  Alamat Dec : {updated_dec['alamat']} | No HP Dec: {updated_dec['no_hp']}")

    print(f"\n6. [DELETE] Menghapus record ID={id3}...")
    deleted = repo.delete(id3)
    print(f"  Status delete ID={id3}: {deleted}")

    print_rows(repo.read_all(decrypt=True), "7. [FINAL STATE] Data Terdekripsi Setelah CRUD", raw=False)
    print_rows(repo.read_all(decrypt=False), "8. [FINAL STATE] Data Ciphertext di MySQL", raw=True)


def run_interactive(repo: EncryptedMySQLRepository, cipher: StreamXORCipher) -> None:
    repo.init_database()
    while True:
        print(
            "\n--- Menu Simulasi CRUD MySQL + Stream XOR ---\n"
            "1. Create (Tambah & Enkripsi Data)\n"
            "2. Read (Tampilkan Data Terdekripsi)\n"
            "3. Read Raw (Lihat Ciphertext di MySQL)\n"
            "4. Update (Ubah & Re-Enkripsi dengan Nonce Baru)\n"
            "5. Delete (Hapus Data)\n"
            "6. Demo Bitwise Stream XOR Trace\n"
            "0. Keluar"
        )
        choice = input("Pilih menu [0-6]: ").strip()
        if choice == "1":
            kode = input("Kode Subjek (mis. MHS-004): ").strip()
            nama = input("Nama Lengkap: ").strip()
            nik = input("NIK: ").strip()
            email = input("Email: ").strip()
            hp = input("No HP: ").strip()
            alamat = input("Alamat: ").strip()
            new_id = repo.create(kode, nama, nik, email, hp, alamat)
            print(f"[OK] Tersimpan terenkripsi di MySQL dengan ID={new_id}")
        elif choice == "2":
            print_rows(repo.read_all(decrypt=True), "Data Terdekripsi", raw=False)
        elif choice == "3":
            print_rows(repo.read_all(decrypt=False), "Data Ciphertext di MySQL", raw=True)
        elif choice == "4":
            rid = int(input("ID Record yang akan diubah: ").strip())
            fields = {}
            for key, label in [
                ("nama_lengkap", "Nama Lengkap baru (kosongkan jika tetap)"),
                ("nik", "NIK baru (kosongkan jika tetap)"),
                ("email", "Email baru (kosongkan jika tetap)"),
                ("no_hp", "No HP baru (kosongkan jika tetap)"),
                ("alamat", "Alamat baru (kosongkan jika tetap)"),
            ]:
                val = input(f"{label}: ").strip()
                if val:
                    fields[key] = val
            ok = repo.update(rid, **fields)
            print("[OK] Data berhasil diupdate dan dienkripsi ulang." if ok else "[!] ID tidak ditemukan.")
        elif choice == "5":
            rid = int(input("ID Record yang akan dihapus: ").strip())
            ok = repo.delete(rid)
            print("[OK] Record dihapus." if ok else "[!] ID tidak ditemukan.")
        elif choice == "6":
            text = input("Masukkan teks uji: ").strip() or "Kriptografi Stream XOR"
            trace = cipher.explain_xor_trace(text)
            for k, v in trace.items():
                print(f"  {k:<16}: {v}")
        elif choice == "0":
            break
        else:
            print("Pilihan tidak valid.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulasi CRUD MySQL dengan Kriptografi Simetris Stream XOR")
    parser.add_argument("--simulate", action="store_true", help="Jalankan simulasi CRUD otomatis end-to-end")
    parser.add_argument("--key", default=os.getenv("XOR_SECRET_KEY", "unsia-kriptografi-sesi6-secret"), help="Kunci simetris Stream XOR")
    args = parser.parse_args()

    cipher = StreamXORCipher(args.key)
    repo = EncryptedMySQLRepository(cipher=cipher, config=MySQLConfig())

    if args.simulate:
        run_simulation(repo, cipher)
    else:
        run_interactive(repo, cipher)


if __name__ == "__main__":
    main()
