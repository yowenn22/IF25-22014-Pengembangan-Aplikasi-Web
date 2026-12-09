"use client";

import { useRef, useState } from "react";

// Alamat API Ringkas (FastAPI). API ini juga yang dipakai /docs di Bagian 2.
const API = "http://localhost:8000";

export default function Ringkas() {
  const [teks, setTeks] = useState("");
  const [memuat, setMemuat] = useState(false);
  const [galat, setGalat] = useState(null);
  const [hasil, setHasil] = useState(null);
  const [hasilTeks, setHasilTeks] = useState("");
  const kendali = useRef(null);

  async function ringkas() {
    kendali.current = new AbortController();
    setMemuat(true);
    setGalat(null);
    setHasil(null);
    setHasilTeks("");
    try {
      const r = await fetch(`${API}/ringkas`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ teks }),
        signal: kendali.current.signal,
      });
      if (!r.ok) {
        const err = new Error("HTTP " + r.status);
        err.status = r.status;
        throw err;
      }
      const data = await r.json();
      setHasil(data);
      setHasilTeks(data.poin.join("\n"));
    } catch (e) {
      // Pembatalan oleh pengguna bukan galat: tidak ada pesan yang tampil.
      if (e.name === "AbortError") return;
      if (e.status === 422) {
        setGalat("Teks terlalu pendek. Tulis minimal 50 karakter.");
      } else {
        setGalat("Gagal meringkas. Coba lagi.");
      }
    } finally {
      setMemuat(false);
    }
  }

  function batalkan() {
    kendali.current?.abort();
  }

  return (
    <main style={{ maxWidth: "640px", margin: "2rem auto", fontFamily: "sans-serif" }}>
      <h1>Ringkas pengumuman</h1>
      <p>Tempel pengumuman kampus, lalu tekan Ringkas.</p>

      <label htmlFor="teks-pengumuman">Pengumuman</label>
      <textarea
        id="teks-pengumuman"
        value={teks}
        onChange={(e) => setTeks(e.target.value)}
        rows={8}
        style={{ display: "block", width: "100%", marginTop: "0.5rem" }}
        placeholder="Tempel pengumuman di sini (minimal 50 karakter)"
      />
      <p>Teks minimal 50 karakter.</p>

      <button onClick={ringkas} disabled={memuat || teks.trim().length === 0}>
        Ringkas
      </button>
      {memuat && (
        <button onClick={batalkan} style={{ marginLeft: "0.5rem" }}>
          Batal
        </button>
      )}

      {memuat && <p role="status">Meringkas, biasanya 5 sampai 15 detik</p>}

      {galat && <p role="alert">{galat}</p>}

      {hasil && (
        <section style={{ marginTop: "1rem" }}>
          <p>Dibuat AI, periksa sebelum dipakai</p>
          <p>Kategori: {hasil.kategori}</p>
          <label htmlFor="hasil-ringkas">Ringkasan (bisa diedit)</label>
          <textarea
            id="hasil-ringkas"
            value={hasilTeks}
            onChange={(e) => setHasilTeks(e.target.value)}
            rows={6}
            style={{ display: "block", width: "100%", marginTop: "0.5rem" }}
          />
        </section>
      )}
    </main>
  );
}
