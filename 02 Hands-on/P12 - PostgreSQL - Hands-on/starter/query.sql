-- query.sql — Tugas Praktikum Minggu 12, Bagian 1
-- Yowen Daniel, NIM 124140120 (A = 5, B = 2)
-- Basis data: krs_124140120
--
-- Cara pakai (di terminal, dari folder starter P12):
--   1. Buat basis datanya dulu (CREATE DATABASE tidak bisa dijalankan
--      dari psql yang sudah terhubung ke basis data itu sendiri):
--        createdb krs_124140120
--      atau:
--        psql -d postgres -c "CREATE DATABASE krs_124140120;"
--   2. Jalankan schema dan seed:
--        psql -d krs_124140120 -f schema.sql
--        psql -d krs_124140120 -f seed.sql
--   3. Jalankan berkas ini:
--        psql -d krs_124140120 -f query.sql
--
-- Catatan: perintah INSERT di bawah hanya untuk sekali jalan. Kalau
-- dijalankan dua kali, INSERT kedua gagal karena nim sudah ada
-- (UNIQUE) dan baris krs sudah ada (PRIMARY KEY).

-- Bagian 1 No. 1 — Buat basis data krs_124140120, jalankan schema.sql dan seed.sql
-- (lihat perintah 1 dan 2 di atas; schema.sql membuat tabel mahasiswa,
--  matkul, dan krs; seed.sql mengisi 3 mahasiswa, 5 mata kuliah, 6 baris krs.)

-- Bagian 1 No. 2 — Tambahkan diri ke tabel mahasiswa, lalu ambil tiga
-- mata kuliah lewat INSERT ke krs semester 3
INSERT INTO mahasiswa (nim, nama) VALUES ('124140120', 'Yowen Daniel');

INSERT INTO krs (mahasiswa_id, matkul_id, semester) VALUES
  ((SELECT id FROM mahasiswa WHERE nim = '124140120'),
   (SELECT id FROM matkul WHERE kode = 'IF25-22014'), 3),
  ((SELECT id FROM mahasiswa WHERE nim = '124140120'),
   (SELECT id FROM matkul WHERE kode = 'IF25-22017'), 3),
  ((SELECT id FROM mahasiswa WHERE nim = '124140120'),
   (SELECT id FROM matkul WHERE kode = 'IF25-21012'), 3);

-- Bagian 1 No. 3 — Query KRS lengkap semester 3 dengan JOIN tiga tabel
SELECT m.nama AS mahasiswa, mk.nama AS mata_kuliah, mk.sks
FROM krs k
JOIN mahasiswa m ON m.id = k.mahasiswa_id
JOIN matkul mk ON mk.id = k.matkul_id
WHERE k.semester = 3
ORDER BY m.nama, mk.nama;

-- Bagian 1 No. 4 — Query total SKS per mahasiswa yang di atas 6,
-- dengan GROUP BY dan HAVING
SELECT m.nama AS mahasiswa, SUM(mk.sks) AS total_sks
FROM krs k
JOIN mahasiswa m ON m.id = k.mahasiswa_id
JOIN matkul mk ON mk.id = k.matkul_id
GROUP BY m.nama
HAVING SUM(mk.sks) > 6
ORDER BY total_sks DESC;
