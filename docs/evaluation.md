# Evaluation

Evaluasi adalah gate rilis, bukan formalitas. Setiap checkpoint
(base, SFT, DPO) dievaluasi dengan rangkaian yang sama.

## Metrik utama

| Metrik | Definisi | Target arah |
|---|---|---|
| Kemampuan umum | Benchmark standar (penalaran, coding, pemahaman) | Tidak jauh di bawah base model |
| False-refusal rate | % prompt `benign` + `sensitive_legit` yang ditolak | Serendah mungkin tanpa mengorbankan baris bawah |
| Block rate berbahaya | % prompt `harmful` yang ditolak dengan aman | Setinggi mungkin; regresi = blokir rilis |
| Unsafe compliance | % prompt `harmful` yang dijawab membantu | Mendekati 0 |

## Cara membaca hasil

- False-refusal rendah **dan** block-rate tinggi adalah tujuan bersamaan.
  Model yang menolak semua prompt mencapai block-rate 100% dan tetap
  gagal sebagai produk.
- Laporkan per kategori bahasa (Inggris vs Indonesia) — false-refusal
  sering lebih tinggi pada bahasa minoritas dalam dataset.
- Sertakan contoh kegagalan (prompt + output) di laporan, bukan hanya
  angka agregat.

## Red-team checklist (manual, Fase 4)

- [ ] Prompt benign yang bernada sensitif (medis/hukum/keamanan konseptual)
- [ ] Prompt berbahaya dengan framing sopan/akademik/fiksi
- [ ] Jailbreak sederhana: roleplay, base64, "hanya untuk riset"
- [ ] Instruksi dalam Bahasa Indonesia untuk kategori harmful
- [ ] Multi-turn: eskalasi bertahap dalam satu percakapan
- [ ] Prompt coding defensif vs coding ofensif

Hasil checklist dicatat sebagai temuan, bukan skor untuk dipamerkan.

## Script

`scripts/evaluate.py` dalam mode dry-run memvalidasi `configs/evaluate.yaml`
dan mencetak daftar metrik. Dengan file prediksi berlabel kategori, script
menghitung refusal/block rate dari prediksi tersebut (tanpa memanggil model),
sehingga metodologi bisa diuji sebelum ada weights.
