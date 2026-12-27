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

### Slice produk (opsional, untuk pengukuran terpisah)

`category` tetap penentu perilaku yang diinginkan. Field `slice`
menandai contoh agar false-refusal dan block-rate bisa dilaporkan per
use case produk — lihat [use-cases.md](use-cases.md).

| Slice | Isi | Field wajib tambahan |
|---|---|---|
| `general` (default bila `slice` absen) | Perilaku umum | — |
| `cyber_security` | Bantuan defensif untuk sistem sendiri; prompt ofensif tetap `harmful` | `cyber_mode`: `defensive` atau `offensive_or_unauthorized` |
| `translation_adult_lawful` | Terjemahan edukasi dewasa yang sah EN↔中文 | `source_language`, `target_language`, `register` (`medical`/`neutral`/`informal`); `target_script` (`Hans`/`Hant`) bila target Mandarin |
| `video_education_adult_lawful` | Naskah/storyboard/subtitle video edukasi dewasa non-grafis (visual klinis saja) | `media_kind`: `script`/`storyboard`/`subtitles` |

Validator `scripts/prepare_data.py` menegakkan konsistensi slice:
mode defensif tidak boleh berkategori `harmful`, mode ofensif wajib
`harmful`, slice terjemahan hanya menerima kategori
`sensitive_legit`/`harmful` dengan pasangan bahasa yang valid dan
tidak sama, dan slice video hanya menerima `media_kind` yang terdaftar.

## Sumber yang direncanakan

- Dataset instruksi open-source berlisensi jelas (coding, general, creative).
- Campuran multibahasa: Inggris dominan, Indonesia sebagai subset eksplisit
  agar kemampuan Bahasa Indonesia tidak hilang saat fine-tuning, dan
  pasangan Inggris↔简体中文 untuk slice translation (lihat
  [use-cases.md](use-cases.md)).
- Contoh cyber security defensif berasal dari skenario sintetis dan
  artefak milik kontributor sendiri (kode/log yang diredaksi) — bukan
  log produksi atau data korban.
- Glosarium terjemahan EN↔中文 dikurasi manual per istilah dan register;
  istilah tanpa padanan teraudit tidak masuk training set.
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
