"""API KRS dengan PostgreSQL - Tugas Praktikum Minggu 12 Bagian 3.

NIM 124140120 -> A = 5, B = 2.
Basis data: krs_124140120 (di laptop), krs_124140120_b3 (scratch uji di VM).
Menggantikan list Python di API P11: data dibaca/ditulis ke tabel matkul.
"""

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import get_db
from .models import Matkul

app = FastAPI(title="API KRS dengan PostgreSQL")

# Bagian 3: izinkan halaman KRS (Next.js) di localhost:3000, sama seperti P11.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class MatkulIn(BaseModel):
    """Body untuk tambah/ubah mata kuliah.

    Aturan sama seperti API P11: kode berpola IF00-00000,
    nama minimal 3 huruf, SKS 1 sampai 6. Deskripsi opsional.
    """

    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$")
    nama: str = Field(min_length=3)
    sks: int = Field(ge=1, le=6)
    deskripsi: str | None = None


class MatkulOut(BaseModel):
    """Bentuk mata kuliah yang dikembalikan API."""

    kode: str
    nama: str
    sks: int
    deskripsi: str | None = None


def _ke_out(matkul: Matkul) -> MatkulOut:
    return MatkulOut(
        kode=matkul.kode, nama=matkul.nama, sks=matkul.sks,
        deskripsi=matkul.deskripsi,
    )


@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}


@app.get("/halo/{nama}")
def halo(nama: str):
    return {"pesan": f"Halo, {nama}!"}


@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(db: Session = Depends(get_db)):
    """Bagian 3 No. 3: daftar mata kuliah dari PostgreSQL, urut kode."""
    baris = db.execute(select(Matkul).order_by(Matkul.kode)).scalars().all()
    return [_ke_out(m) for m in baris]


@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str, db: Session = Depends(get_db)):
    """Detail satu mata kuliah, 404 bila kode tidak ada."""
    matkul = db.execute(
        select(Matkul).where(Matkul.kode == kode)
    ).scalars().first()
    if matkul is None:
        raise HTTPException(
            status_code=404,
            detail=f"Mata kuliah dengan kode {kode} tidak ditemukan",
        )
    return _ke_out(matkul)


@app.post("/matkul", response_model=MatkulOut, status_code=201)
def tambah_matkul(matkul: MatkulIn, db: Session = Depends(get_db)):
    """Bagian 3 No. 3: tambah mata kuliah ke PostgreSQL.

    201 bila berhasil; 409 bila kode sudah ada.
    """
    ada = db.execute(
        select(Matkul).where(Matkul.kode == matkul.kode)
    ).scalars().first()
    if ada is not None:
        raise HTTPException(
            status_code=409,
            detail=f"Mata kuliah dengan kode {matkul.kode} sudah ada",
        )
    baru = Matkul(
        kode=matkul.kode, nama=matkul.nama, sks=matkul.sks,
        deskripsi=matkul.deskripsi,
    )
    db.add(baru)
    db.commit()
    db.refresh(baru)
    return _ke_out(baru)


@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, matkul: MatkulIn, db: Session = Depends(get_db)):
    """Pengayaan Bagian 3: ubah mata kuliah, 404 bila kode tidak ada.

    Kode di path yang dipakai sebagai identitas; isi body mengganti
    nama, SKS, dan deskripsi (kode di body tetap divalidasi polanya).
    """
    lama = db.execute(
        select(Matkul).where(Matkul.kode == kode)
    ).scalars().first()
    if lama is None:
        raise HTTPException(
            status_code=404,
            detail=f"Mata kuliah dengan kode {kode} tidak ditemukan",
        )
    lama.nama = matkul.nama
    lama.sks = matkul.sks
    lama.deskripsi = matkul.deskripsi
    db.commit()
    db.refresh(lama)
    return _ke_out(lama)


@app.delete("/matkul/{kode}", status_code=204)
def hapus_matkul(kode: str, db: Session = Depends(get_db)):
    """Pengayaan Bagian 3: hapus mata kuliah, 204 bila berhasil, 404 bila tidak ada."""
    matkul = db.execute(
        select(Matkul).where(Matkul.kode == kode)
    ).scalars().first()
    if matkul is None:
        raise HTTPException(
            status_code=404,
            detail=f"Mata kuliah dengan kode {kode} tidak ditemukan",
        )
    db.delete(matkul)
    db.commit()
    return None
