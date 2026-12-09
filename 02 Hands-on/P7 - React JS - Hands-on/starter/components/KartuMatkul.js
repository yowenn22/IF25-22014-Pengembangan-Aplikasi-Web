// P7 TODO 1.1: komponen KartuMatkul({ kode, nama, sks }) berupa <article>
// bergaya kartu.module.css. Tombol Ambil diisi dari page.js lewat props.
import styles from "./kartu.module.css";

export default function KartuMatkul({ kode, nama, sks, onAmbil, diambil, nonaktif }) {
  return (
    <article className={styles.kartu}>
      <h2>{nama}</h2>
      <p>
        {kode} · {sks} SKS
      </p>
      <button type="button" onClick={onAmbil} disabled={diambil || nonaktif}>
        {diambil ? "Sudah diambil" : "Ambil mata kuliah"}
      </button>
    </article>
  );
}
