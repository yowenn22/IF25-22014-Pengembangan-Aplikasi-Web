import os
from typing import Literal

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ValidationError

load_dotenv()
MODE = os.environ.get("LLM_MODE", "tiruan")
BASE = os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1")
MODEL = os.environ.get("LLM_MODEL", "llama3.2")
KUNCI = os.environ.get("LLM_API_KEY", "")

app = FastAPI(title="API Ringkas")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# TODO 1: model masukan dan keluaran.
# A = 5 (digit terakhir NIM 124140120 adalah 0, jadi A = 5):
# teks minimal 50 karakter, maksimal 4000 + 100*A = 4500 karakter.
class TeksIn(BaseModel):
    teks: str = Field(min_length=50, max_length=4500)


class Ringkasan(BaseModel):
    poin: list[str] = Field(min_length=1, max_length=3)
    kategori: Literal["akademik", "kegiatan", "beasiswa", "lainnya"]


SISTEM = """Kamu meringkas pengumuman kampus untuk mahasiswa. Balas HANYA JSON: {"poin": [maks 3 kalimat], "kategori": salah satu dari akademik, kegiatan, beasiswa, lainnya}. Jangan menambah fakta."""

# Balasan mode tiruan: 2 poin contoh berkategori "lainnya".
CONTOH_TIRUAN = Ringkasan(
    poin=[
        "Ini ringkasan contoh dari mode tiruan.",
        "Ganti LLM_MODE ke sungguhan untuk meringkas dengan model.",
    ],
    kategori="lainnya",
)


# TODO 2: panggil model lewat API chat completions.
# trust_env=False: panggilan ke Ollama di localhost tidak boleh lewat
# proxy dari environment (di sebagian mesin, variabel HTTP_PROXY/NO_PROXY
# membuat httpx gagal mem-parsing alamat localhost); di laptop tanpa
# variabel proxy, perilaku kode ini sama persis dengan AsyncClient biasa.
# Header Authorization hanya dikirim bila ada kunci: httpx menolak
# header "Bearer " kosong (LocalProtocolError), padahal Ollama lokal
# tidak butuh kunci sama sekali.
async def tanya_llm(sistem: str, isi: str) -> str:
    headers = {"Authorization": f"Bearer {KUNCI}"} if KUNCI else {}
    async with httpx.AsyncClient(timeout=60, trust_env=False) as c:
        r = await c.post(
            f"{BASE}/chat/completions",
            headers=headers,
            json={
                "model": MODEL,
                "messages": [
                    {"role": "system", "content": sistem},
                    {"role": "user", "content": isi},
                ],
            },
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]


@app.get("/")
def root():
    return {"pesan": "API Ringkas berjalan", "mode": MODE}


@app.post("/ringkas", response_model=Ringkasan)
async def ringkas(m: TeksIn):
    if MODE == "tiruan":
        return CONTOH_TIRUAN
    try:
        jawaban = await tanya_llm(SISTEM, m.teks)
    except (httpx.HTTPError, httpx.InvalidURL, KeyError, IndexError):
        # Penyedia gagal dihubungi / jawabannya tidak punya isi:
        # kesalahan layanan hulu, jadi 502, bukan 4xx. InvalidURL
        # ditangkap juga: di httpx 0.29 ia bukan turunan HTTPError.
        raise HTTPException(502, "Layanan AI gagal dihubungi")
    try:
        return Ringkasan.model_validate_json(jawaban)
    except ValidationError:
        # Jawaban model bukan JSON Ringkasan yang valid: 502.
        raise HTTPException(502, "Jawaban AI tidak sesuai format")
