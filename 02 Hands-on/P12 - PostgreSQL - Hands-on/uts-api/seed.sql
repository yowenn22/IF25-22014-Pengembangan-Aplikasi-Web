-- Skema + seed Rak Buku Pribadi (Tugas Praktikum Minggu 12 Bagian 4)
-- Database: rakbuku_124140120
-- Jalankan: PGPASSWORD=<password> psql -h 127.0.0.1 -U <user> -d rakbuku_124140120 -f seed.sql
-- Data buku disalin dari uts-paw/app/public/data/koleksi.json (10 buku).

CREATE TABLE IF NOT EXISTS kategori (
  id SERIAL PRIMARY KEY,
  nama VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS item (
  id SERIAL PRIMARY KEY,
  judul TEXT NOT NULL,
  kategori_id INT NOT NULL REFERENCES kategori(id),
  penulis TEXT NOT NULL,
  tahun_terbit INT CHECK (tahun_terbit BETWEEN 1500 AND 2100),
  status VARCHAR(20) NOT NULL CHECK (status IN ('dimiliki', 'sedang dibaca', 'ingin dibeli'))
);

INSERT INTO kategori (nama) VALUES
  ('Novel'),
  ('Pengembangan Diri'),
  ('Keuangan'),
  ('Teknologi'),
  ('Filsafat')
ON CONFLICT (nama) DO NOTHING;

-- id kategori: 1 Novel, 2 Pengembangan Diri, 3 Keuangan, 4 Teknologi, 5 Filsafat
INSERT INTO item (judul, kategori_id, penulis, tahun_terbit, status) VALUES
  ('Bumi', 1, 'Tere Liye', 2014, 'dimiliki'),
  ('Laskar Pelangi', 1, 'Andre Hirata', 2005, 'sedang dibaca'),
  ('Negeri 5 Menara', 1, 'Ahmad Fuadi', 2009, 'ingin dibeli'),
  ('Filosofi Teras', 2, 'Henry Manampiring', 2018, 'sedang dibaca'),
  ('The Psychology of Money', 3, 'Morgen Housel', 2020, 'dimiliki'),
  ('Pemrograman Java Untuk Pemula', 4, 'Budi Raharjo', 2021, 'dimiliki'),
  ('Matahari', 1, 'Tere Liye', 2016, 'ingin dibeli'),
  ('Belajar Web Development', 4, 'Andi Setiawan', 2022, 'sedang dibaca'),
  ('Dunia Sophie', 5, 'Jostein Gaarder', 1991, 'ingin dibeli'),
  ('Rich Dad Poor Dad', 3, 'Robert T. Kiyosaki', 1997, 'dimiliki');
