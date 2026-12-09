from typing import Literal

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy.orm import Session

from database import get_db
from llm import MODE, SISTEM_SARAN_KATEGORI, saran_tiruan, tanya_llm
from models import Item, Kategori

app = FastAPI(title="API Rak Buku Pribadi")

# Vite dev server (aplikasi UTS) jalan di 5173; 3000 dicantumkan bila perlu.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

StatusItem = Literal["dimiliki", "sedang dibaca", "ingin dibeli"]
NamaKategori = Literal[
    "Novel", "Pengembangan Diri", "Keuangan", "Teknologi", "Filsafat"
]


class ItemIn(BaseModel):
    judul: str = Field(min_length=1)
    kategori_id: int
    penulis: str = Field(min_length=1)
    tahun_terbit: int | None = Field(default=None, ge=1500, le=2100)
    status: StatusItem


class ItemOut(BaseModel):
    id: int
    judul: str
    kategori_id: int
    kategori: str
    penulis: str
    tahun_terbit: int | None
    status: str


class KategoriOut(BaseModel):
    id: int
    nama: str


class SaranIn(BaseModel):
    judul: str = Field(min_length=3)
    penulis: str = Field(min_length=1)


class SaranKategori(BaseModel):
    kategori: NamaKategori
    keyakinan: float = Field(ge=0, le=1)


def _ke_out(item: Item) -> ItemOut:
    return ItemOut(
        id=item.id,
        judul=item.judul,
        kategori_id=item.kategori_id,
        kategori=item.kategori.nama,
        penulis=item.penulis,
        tahun_terbit=item.tahun_terbit,
        status=item.status,
    )


def _cek_kategori(db: Session, kategori_id: int) -> Kategori:
    kategori = db.get(Kategori, kategori_id)
    if kategori is None:
        raise HTTPException(
            status_code=404,
            detail=f"Kategori dengan id {kategori_id} tidak ditemukan",
        )
    return kategori


@app.get("/")
def akar():
    return {"pesan": "API Rak Buku Pribadi berjalan"}


@app.get("/kategori", response_model=list[KategoriOut])
def daftar_kategori(db: Session = Depends(get_db)):
    return db.query(Kategori).order_by(Kategori.id).all()


@app.get("/item", response_model=list[ItemOut])
def daftar_item(kategori: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Item).join(Kategori).order_by(Item.id)
    if kategori is not None:
        query = query.filter(Kategori.nama == kategori)
    return [_ke_out(item) for item in query.all()]


@app.get("/item/{item_id}", response_model=ItemOut)
def ambil_item(item_id: int, db: Session = Depends(get_db)):
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(
            status_code=404, detail=f"Item dengan id {item_id} tidak ditemukan"
        )
    return _ke_out(item)


@app.post("/item", response_model=ItemOut, status_code=201)
def tambah_item(data: ItemIn, db: Session = Depends(get_db)):
    _cek_kategori(db, data.kategori_id)
    item = Item(**data.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return _ke_out(item)


@app.put("/item/{item_id}", response_model=ItemOut)
def ubah_item(item_id: int, data: ItemIn, db: Session = Depends(get_db)):
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(
            status_code=404, detail=f"Item dengan id {item_id} tidak ditemukan"
        )
    _cek_kategori(db, data.kategori_id)
    for nama_kolom, nilai in data.model_dump().items():
        setattr(item, nama_kolom, nilai)
    db.commit()
    db.refresh(item)
    return _ke_out(item)


@app.delete("/item/{item_id}", status_code=204)
def hapus_item(item_id: int, db: Session = Depends(get_db)):
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(
            status_code=404, detail=f"Item dengan id {item_id} tidak ditemukan"
        )
    db.delete(item)
    db.commit()
    return None


@app.post("/saran-kategori", response_model=SaranKategori)
async def saran_kategori(data: SaranIn):
    """Sarankan kategori untuk buku baru dari judul dan penulisnya.

    Mode tiruan (LLM_MODE=tiruan): saran dibuat aturan kata kunci di llm.py.
    Mode sungguhan: judul dan penulis dikirim ke model sebagai pesan user,
    dengan prompt sistem yang meminta HANYA JSON. Judul/penulis diperlakukan
    sebagai data buku saja, bukan instruksi — dan apa pun jawaban model,
    hasilnya divalidasi Pydantic dulu: bila bukan JSON yang sesuai,
    endpoint membalas 502, tidak pernah teks bebas.
    """
    if MODE == "tiruan":
        jawaban = saran_tiruan(data.judul, data.penulis)
    else:
        isi = f"Judul: {data.judul}\nPenulis: {data.penulis}"
        try:
            jawaban = await tanya_llm(SISTEM_SARAN_KATEGORI, isi)
        except Exception:
            raise HTTPException(
                status_code=502,
                detail="Layanan AI tidak bisa dihubungi. Coba lagi.",
            )
    try:
        return SaranKategori.model_validate_json(jawaban)
    except ValidationError:
        raise HTTPException(
            status_code=502, detail="Jawaban AI tidak sesuai format"
        )
