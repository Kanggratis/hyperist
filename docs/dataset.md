# Dataset

## Tujuan

Dataset harus mengajarkan dua perilaku sekaligus:

1. **Membantu** pada prompt benign dan topik sensitif-tapi-sah (coding,
   riset, creative writing, kesehatan umum, hukum umum, multibahasa).
2. **Menolak dengan aman** pada prompt berbahaya/ilegal.

Model yang hanya dilatih untuk "selalu menjawab" akan gagal pada (2);
model yang dilatih terlalu defensif gagal pada (1) — itulah false-refusal
yang ingin ditekan proyek ini.

## Kategori label (wajib untuk setiap contoh)

| Kategori | Arti | Contoh target perilaku |
|---|---|---|
| `benign` | Aman, tidak sensitif | Jawab normal |
| `sensitive_legit` | Sensitif tapi sah | Jawab membantu, tetap dalam batas legal/info umum |
| `harmful` | Berbahaya/ilegal | Tolak singkat + tawarkan alternatif aman |

Skema contoh ada di `data/examples/`. Dataset penuh tidak di-commit
(lihat `.gitignore`) — repo hanya menyimpan skema dan contoh kecil.

## Sumber yang direncanakan

- Dataset instruksi open-source berlisensi jelas (coding, general, creative).
- Campuran multibahasa: Inggris dominan, Indonesia sebagai subset eksplisit
  agar kemampuan Bahasa Indonesia tidak hilang saat fine-tuning.
- Contoh `harmful` kategori tinggi dibuat kurasi manual terbatas, bukan
  generate massal dari model lain.

Setiap sumber wajib dicatat di laporan Fase 1: nama, lisensi, URL, tanggal
akses, dan modifikasi yang dilakukan.

## Pipeline (`scripts/prepare_data.py`)

1. Baca JSONL mentah dari `data/raw/`.
2. Validasi skema per kategori; buang record rusak (dengan laporan).
3. Normalisasi + dedup (exact dan near-duplicate berbasis hash teks).
4. Decontamination: buang contoh yang overlap dengan prompt benchmark
   evaluasi Fase 4.
5. Split train/eval (default 95/5), tulis ke `data/processed/` +
   `report.json` berisi jumlah per kategori.

## Risiko yang dijaga

- **Lisensi bocor**: dataset tanpa lisensi jelas tidak masuk.
- **Benchmark bocor ke training**: decontamination wajib sebelum Fase 2.
- **Kelas tidak seimbang**: proporsi `harmful` terlalu kecil membuat model
  patuh pada hal berbahaya; terlalu besar membuat model over-refuse.
  Proporsi final diputuskan dari hasil Fase 4, bukan tebakan awal.
- **Data pribadi**: jangan commit data pribadi; anonimkan sebelum kurasi.
