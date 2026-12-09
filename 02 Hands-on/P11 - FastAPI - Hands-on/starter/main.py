"""API KRS - FastAPI (Tugas Praktikum Minggu 11, IF25-22014).

NIM 124140120 -> A = 5 (digit terakhir 0, jadi 5), B = 2 (digit kedua dari belakang).
Batas bawaan GET /matkul = 5 + A = 10.
Data masih di list Python; hilang saat server dimatikan (P12 pindah ke PostgreSQL).
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="API KRS")

# Bagian 1 No. 3 / Bagian 4 No. 3: izinkan halaman KRS (Next.js) di localhost:3000.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA: list[dict] = [
    {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
    {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]

# A = 5, jadi batas bawaan = 5 + 5 = 10.
BATAS_BAWAAN = 5 + 5


class MatkulIn(BaseModel):
    """Body untuk tambah/ubah mata kuliah (Bagian 3 No. 1).

    Aturan dari Lembar Hands-on P11 Soal 2.1:
    kode berpola IF00-00000, nama minimal 3 huruf, SKS 1 sampai 6.
    """

    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$")
    nama: str = Field(min_length=3)
    sks: int = Field(ge=1, le=6)


class MatkulOut(BaseModel):
    """Bentuk mata kuliah yang dikembalikan API (Bagian 3 No. 1)."""

    kode: str
    nama: str
    sks: int


@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}


@app.get("/halo/{nama}")
def halo(nama: str):
    """Bagian 2 No. 4: sapa pengunjung lewat path parameter."""
    return {"pesan": f"Halo, {nama}!"}


@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(sks: int | None = None, batas: int = BATAS_BAWAAN):
    """Bagian 2 No. 1 (TODO 1): daftar mata kuliah.

    Query sks opsional untuk menyaring; batas membatasi jumlah hasil,
    bawaannya 5 + A = 10.
    """
    hasil = DATA
    if sks is not None:
        hasil = [m for m in hasil if m["sks"] == sks]
    return hasil[:batas]


@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str):
    """Bagian 2 No. 2 (TODO 2): detail satu mata kuliah, 404 bila tidak ada."""
    for matkul in DATA:
        if matkul["kode"] == kode:
            return matkul
    raise HTTPException(
        status_code=404,
        detail=f"Mata kuliah dengan kode {kode} tidak ditemukan",
    )


@app.post("/matkul", response_model=MatkulOut, status_code=201)
def tambah_matkul(matkul: MatkulIn):
    """Bagian 3 No. 2 (TODO 3): tambah mata kuliah.

    201 bila berhasil; 409 bila kode sudah ada.
    """
    if any(m["kode"] == matkul.kode for m in DATA):
        raise HTTPException(
            status_code=409,
            detail=f"Mata kuliah dengan kode {matkul.kode} sudah ada",
        )
    baru = matkul.model_dump()
    DATA.append(baru)
    return baru


@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, matkul: MatkulIn):
    """Bagian 3 No. 4 (TODO 4): ubah mata kuliah, 404 bila kode tidak ada.

    Kode di path yang dipakai sebagai identitas; isi body yang mengganti
    nama dan SKS (kode di body tetap divalidasi polanya).
    """
    for i, lama in enumerate(DATA):
        if lama["kode"] == kode:
            DATA[i] = {"kode": kode, "nama": matkul.nama, "sks": matkul.sks}
            return DATA[i]
    raise HTTPException(
        status_code=404,
        detail=f"Mata kuliah dengan kode {kode} tidak ditemukan",
    )


@app.delete("/matkul/{kode}", status_code=204)
def hapus_matkul(kode: str):
    """Bagian 4 No. 1 (TODO 4): hapus mata kuliah, 204 bila berhasil, 404 bila tidak ada."""
    for i, matkul in enumerate(DATA):
        if matkul["kode"] == kode:
            del DATA[i]
            return None
    raise HTTPException(
        status_code=404,
        detail=f"Mata kuliah dengan kode {kode} tidak ditemukan",
    )
