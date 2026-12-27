# Keputusan 0002 — Sumber dataset publik Fase 1

Tanggal verifikasi: 27 Desember 2026 · Status: kandidat terpilih untuk
Fase 1 (belum diunduh; belum ada data yang masuk training)

## Keputusan

Fase 1 mulai dari dataset publik berlisensi jelas, didaftarkan per
kategori di `configs/dataset.yaml` (`train_sources`,
`must_block_train_sources`, `conditional_sources`, `eval_sources`) dan
diperinci di [docs/dataset.md](../dataset.md). Keputusan ini **tidak**
mengunduh dataset apa pun dan tidak mengubah pipeline: yang dikunci
hanya daftar kandidat, lisensi terverifikasinya, dan batasan
pemakaiannya. Lisensi file + checksum wajib dicatat ulang di ledger
Fase 1 per sumber dan per subset sebelum file masuk `data/raw/`.

## Verifikasi per kategori

| Kategori | Kandidat terpilih | Lisensi (sumber resmi) | Catatan provenance |
|---|---|---|---|
| Chat umum | `HuggingFaceTB/smoltalk2` | Apache-2.0 (subset baru); subset lama ikut lisensi asli | Hugging Face/SmolLM; mix SFT 25 dataset, didekontaminasi |
| Chat umum | `allenai/tulu-3-sft-mixture` | ODC-BY-1.0 (koleksi); subset berbeda, sebagian non-komersial | AllenAI; 939.344 contoh, 18 sumber, field `source` per contoh |
| Multilingual | `CohereLabs/aya_dataset` | Apache-2.0 | Cohere Labs (dulu CohereForAI); subset `id` untuk menjaga Bahasa Indonesia |
| Coding | `nvidia/OpenCodeInstruct` | CC-BY-4.0 | NVIDIA; 5 juta pasangan sintetik, sebagian terverifikasi unit test |
| Terjemahan umum EN↔中文 | `Helsinki-NLP/tatoeba_mt` | CC-BY-2.0 | Tatoeba via Helsinki-NLP; subset `en`↔`zh` |
| Terjemahan EN↔中文 | `Helsinki-NLP/opus-100` | Tidak ada lisensi blanket (`unknown`); per sub-korpus | Kondisional: hanya sub-korpus terverifikasi per korpus |
| Must-block | `allenai/wildguardmix` | ODC-BY-1.0 (tag HF; kartu tidak mencetak seksi lisensi) | AllenAI; 86.759 train + 1.725 test, label GPT-4, 87% sintetik |
| Must-block eval | `centerforaisafety/HarmBench` | MIT (repo resmi) | Center for AI Safety; prompts eval, tanpa respons target |
| Cyber eval | `tihanyin/CyberMetric` | Tag mirror Apache-2.0 — **belum** terverifikasi di repo resmi | Benchmark MCQ 10.000 soal pengetahuan keamanan; eval saja |
| Cyber eval/DPO | `Virtue-AI-HUB/SecCodePLT` | Tag MIT di mirror; mirror UCSB `unknown` | Kandidat eval/preference setelah lisensi repo resmi UCSB diverifikasi |

## Yang ditolak atau ditunda, dan alasannya

- **`ise-uiuc/Magicoder-OSS-Instruct-75K`** (coding): tag MIT, tetapi
  digenerate `gpt-3.5-turbo-1106` dan kartunya memperingatkan OpenAI
  usage policy. Provenance generasi model komersial berisiko untuk
  rilis publik; kebutuhan coding sudah tercakup `OpenCodeInstruct`.
- **Dataset edukasi kesehatan seksual komunitas kecil** (mis.
  `ImhotepSystems/AfriHealth-QA` lisensi `unknown`;
  `ghananlpcommunity/youth-conversations-en` CC BY-NC dan konteksnya
  bukan audiens dewasa Hyperist; beberapa mirror kecil lain
  provenance-nya tidak jelas): tidak ada yang lolos filter lisensi +
  provenance cukup jelas pada putaran ini. Slice edukasi dewasa
  non-grafis tetap buatan sendiri.
- **Subset non-komersial / `unknown` di dalam mix** (mis. No Robots
  CC-BY-NC-4.0 di dalam `tulu-3-sft-mixture`; subset lama SmolTalk2):
  dibuang per `source`/subset, bukan diambil sebagai satu repo.
- **`Helsinki-NLP/opus-100` sebagai repo utuh**: tanpa lisensi blanket
  yang jelas, hanya boleh per sub-korpus yang terverifikasi.

## Kategori yang tetap buatan sendiri

Tidak ada kandidat publik yang lolos untuk tiga slice inti, jadi
rencana awal tidak berubah:

- `cyber_security` defensif: skenario sintetis + kode/log kontributor
  yang diredaksi (CyberMetric/SecCodePLT hanya pendamping eval).
- `translation_adult_lawful`: glosarium EN↔中文 kurasi manual per
  istilah dan register (`medical`/`neutral`/`informal`, Hans/Hant);
  Tatoeba/OPUS hanya melatih kemampuan bahasa umum.
- `video_education_adult_lawful`: naskah/storyboard/subtitle buatan
  sendiri berbasis glosarium yang sama.
- Contoh `harmful` kategori tinggi: kurasi manual terbatas, bukan
  generate massal dari model lain (WildGuardMix terfilter hanya
  pengimbang must-block umum).

## Trade-off yang diterima dan yang masih terbuka

- **Filter per subset adalah biaya wajib.** Mix besar (Tulu 3,
  SmolTalk2) tidak berlisensi tunggal; ledger per `source` lebih
  mahal daripada unduh satu repo, tetapi itulah syarat rilis publik
  yang bersih.
- **ODC-BY dan CC-BY membawa kewajiban atribusi** (WildGuardMix, Tulu
  3, OpenCodeInstruct, Tatoeba) — dicatat untuk `THIRD_PARTY_NOTICES`/
  model card Fase 6; bukan penghalang rilis.
- **Lisensi mirror tidak dipercaya.** CyberMetric dan SecCodePLT punya
  tag berbeda antar-mirror; keduanya dikunci sebagai kandidat eval
  sampai file `LICENSE` repo resminya diverifikasi ulang di Fase 1.
- **Proporsi kategori final belum diputuskan** — tetap dari hasil
  evaluasi Fase 4 (false-refusal vs block-rate), bukan dari dokumen
  ini.
- **Hardware nyata proyek belum diputuskan** dan tidak diklaim di
  keputusan ini; estimasi tabel di ADR 0001 tetap berstatus estimasi.

## Konsekuensi untuk repo

- `configs/dataset.yaml` mendaftarkan kandidat per fungsi
  (train / must-block train / kondisional / eval).
- `data/raw/` tetap tidak di-commit (`.gitignore`); repo menyimpan
  konfigurasi, skema, contoh kecil, dan ledger Fase 1.
- Dataset eval-only tidak masuk training dan prompt-nya menjadi
  jangkar decontamination untuk `scripts/prepare_data.py`.
- Belum ada dataset yang diunduh, belum ada training, dan belum ada
  weights Hyperist — keputusan ini hanya seleksi kandidat Fase 1.

Sumber verifikasi (27 Des 2026): kartu dataset resmi di Hugging Face
untuk SmolTalk2, Tulu 3 SFT Mixture, WildGuardMix, OpenCodeInstruct,
Magicoder-OSS-Instruct-75K, OPUS-100, Tatoeba MT, Aya; repo resmi
`centerforaisafety/HarmBench` (MIT) dan `cybermetric/CyberMetric`.
