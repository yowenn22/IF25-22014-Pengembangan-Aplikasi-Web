"""Coba SQLAlchemy: baca dan tambah mata kuliah di PostgreSQL.

Jalankan dari folder starter/ (tempat berkas .env berada):
    python coba.py

Skrip ini aman dijalankan dua kali: sebelum menambah, kode dicek dulu.
Kalau sudah ada, insert dilewati dan tidak terjadi duplikat.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.models import Matkul

KODE_BARU = "IF25-21030"
NAMA_BARU = "Sistem Operasi"
SKS_BARU = 3


def cetak_sks_3(db: Session) -> None:
    stmt = select(Matkul).where(Matkul.sks == 3).order_by(Matkul.nama)
    for matkul in db.scalars(stmt):
        print(f"{matkul.kode} - {matkul.nama} ({matkul.sks} SKS)")


def main() -> None:
    with Session(engine) as db:
        print("Mata kuliah SKS 3 urut nama:")
        cetak_sks_3(db)

        sudah_ada = db.scalar(select(Matkul).where(Matkul.kode == KODE_BARU))
        if sudah_ada is None:
            db.add(Matkul(kode=KODE_BARU, nama=NAMA_BARU, sks=SKS_BARU))
            # db.commit()  # DIHAPUS untuk uji No. 4: tanpa commit, data tidak tersimpan
            print(f"\nDitambah: {KODE_BARU} - {NAMA_BARU} ({SKS_BARU} SKS)")
        else:
            print(f"\n{KODE_BARU} sudah ada, tidak ditambah lagi.")

        print("\nMata kuliah SKS 3 urut nama (sesudah tambah):")
        cetak_sks_3(db)


if __name__ == "__main__":
    main()
