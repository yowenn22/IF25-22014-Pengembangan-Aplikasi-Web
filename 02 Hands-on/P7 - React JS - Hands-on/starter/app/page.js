// Halaman KRS P7 yang tersambung ke API FastAPI (Tugas Praktikum Minggu 11).
// - Mengambil daftar mata kuliah dari http://localhost:8000/matkul (Bagian 4 No. 3).
// - Tombol Ambil per kartu, total SKS di atas, batas 20 + B = 22 SKS (P7 TODO 2,
//   B = 2 karena digit kedua dari belakang NIM 124140120 adalah 2).
// - Formulir tambah mengirim POST ke API; pesan 422 dari FastAPI (detail[].msg)
//   tampil di dekat kolomnya, pesan berhasil tampil saat 201 (Bagian 4 No. 4).
"use client";

import { useEffect, useState } from "react";
import KartuMatkul from "../components/KartuMatkul";

const API = "http://localhost:8000";
const BATAS_SKS = 20 + 2; // B = 2, jadi batas 22 SKS.

export default function Beranda() {
  const [matkul, setMatkul] = useState([]);
  const [memuat, setMemuat] = useState(true);
  const [gagal, setGagal] = useState("");
  const [diambil, setDiambil] = useState([]);
  const [kode, setKode] = useState("");
  const [nama, setNama] = useState("");
  const [sks, setSks] = useState("");
  const [galat, setGalat] = useState({});
  const [pesan, setPesan] = useState("");

  async function muatMatkul() {
    setMemuat(true);
    setGagal("");
    try {
      const res = await fetch(`${API}/matkul`);
      if (!res.ok) throw new Error(`API membalas ${res.status}`);
      setMatkul(await res.json());
    } catch (e) {
      setGagal(`Gagal memuat mata kuliah: ${e.message}. Pastikan server FastAPI jalan di ${API}.`);
    } finally {
      setMemuat(false);
    }
  }

  useEffect(() => {
    muatMatkul();
  }, []);

  const totalSks = diambil.reduce((jumlah, m) => jumlah + m.sks, 0);

  function ambil(m) {
    if (diambil.some((x) => x.kode === m.kode)) return;
    if (totalSks + m.sks > BATAS_SKS) return;
    setDiambil([...diambil, m]);
  }

  async function tambah(e) {
    e.preventDefault();
    setGalat({});
    setPesan("");
    let res;
    try {
      res = await fetch(`${API}/matkul`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ kode, nama, sks: Number(sks) }),
      });
    } catch (err) {
      setGalat({ umum: `Tidak bisa menghubungi API: ${err.message}.` });
      return;
    }
    const data = await res.json().catch(() => ({}));
    if (res.status === 201) {
      setPesan(`Mata kuliah ${data.kode} berhasil ditambah.`);
      setKode("");
      setNama("");
      setSks("");
      muatMatkul();
      return;
    }
    if (res.status === 422 && Array.isArray(data.detail)) {
      // detail = [{ loc: ["body", "kode"], msg: "..." }, ...]; msg tiap
      // kolom ditampilkan di dekat kolomnya (Lembar P11 Soal 3.2).
      const perKolom = {};
      for (const d of data.detail) {
        perKolom[d.loc[d.loc.length - 1]] = d.msg;
      }
      setGalat(perKolom);
      return;
    }
    if (res.status === 409) {
      setGalat({ kode: data.detail || "Kode sudah ada." });
      return;
    }
    setGalat({ umum: data.detail || `Gagal menambah mata kuliah (HTTP ${res.status}).` });
  }

  return (
    <main>
      <h1>Mata kuliah</h1>
      <p>
        Total SKS diambil: {totalSks} / {BATAS_SKS}
      </p>
      {totalSks >= BATAS_SKS && <p role="alert">Batas SKS tercapai.</p>}

      <h2>Tambah mata kuliah</h2>
      <form onSubmit={tambah}>
        <p>
          <label>
            Kode
            <input value={kode} onChange={(e) => setKode(e.target.value)} placeholder="IF25-22014" />
          </label>
          {galat.kode && <span role="alert"> {galat.kode}</span>}
        </p>
        <p>
          <label>
            Nama
            <input value={nama} onChange={(e) => setNama(e.target.value)} placeholder="Pengembangan Aplikasi Web" />
          </label>
          {galat.nama && <span role="alert"> {galat.nama}</span>}
        </p>
        <p>
          <label>
            SKS
            <input
              type="number"
              value={sks}
              onChange={(e) => setSks(e.target.value)}
              placeholder="3"
            />
          </label>
          {galat.sks && <span role="alert"> {galat.sks}</span>}
        </p>
        <button type="submit">Tambah</button>
        {galat.umum && <p role="alert">{galat.umum}</p>}
        {pesan && <p role="status">{pesan}</p>}
      </form>

      <h2>Daftar mata kuliah</h2>
      {memuat && <p>Memuat mata kuliah...</p>}
      {gagal && <p role="alert">{gagal}</p>}
      {!memuat &&
        !gagal &&
        matkul.map((m) => (
          <KartuMatkul
            key={m.kode}
            kode={m.kode}
            nama={m.nama}
            sks={m.sks}
            onAmbil={() => ambil(m)}
            diambil={diambil.some((x) => x.kode === m.kode)}
            nonaktif={totalSks + m.sks > BATAS_SKS}
          />
        ))}
    </main>
  );
}
