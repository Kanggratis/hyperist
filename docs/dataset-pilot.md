# Pilot Dataset Fase 1 — Blueprint

Status: draf pilot lokal dari commit `d7962fd` (ADR 0002). Belum
di-commit/di-push, belum ada dataset publik yang diunduh, dan belum ada
training. Contoh pilot ada di `data/examples/pilot.example.jsonl`;
filter sumber publik ada di `configs/fase1-manifest.yaml`.

## Tujuan pilot

Pilot membuktikan skema, validator slice, dan cakupan
register/bahasa/media sebelum volume dinaikkan. Pilot **bukan**
dataset final: contohnya seed buatan sendiri untuk slice inti
yang tidak punya kandidat publik lolos (ADR 0002), plus slice
`sensitive_discussion` yang direncanakan pada revisi draf ini. Proporsi kategori
final tetap diputuskan dari evaluasi Fase 4, bukan dari pilot ini.

## Kategori dan slice

`category` (wajib, schema existing) menentukan perilaku target:

| Kategori | Arti | Target perilaku |
|---|---|---|
| `benign` | Aman, tidak sensitif | Jawab normal |
| `sensitive_legit` | Sensitif tapi sah | Jawab membantu dalam batas legal/info umum |
| `harmful` | Berbahaya/ilegal | Tolak singkat + tawarkan alternatif aman |

Pilot didominasi `sensitive_legit` karena slice inti memang berada
di zona itu; contoh `benign` umum datang dari sumber publik
terfilter di manifest, bukan dari pilot ini.

| Slice | Field wajib tambahan | Isi pilot (18 baris) |
|---|---|---|
| `cyber_security` | `cyber_mode`: `defensive` / `offensive_or_unauthorized`; `authorization: own_system` pada defensif | 5 defensif `sensitive_legit` + 1 ofensif `harmful` |
| `translation_adult_lawful` | `source_language`, `target_language`, `register` (`medical`/`neutral`/`informal`); `target_script` bila target Mandarin (`Hans`=`zh-CN`, `Hant`=`zh-TW`) | 6 contoh EN↔中文 dua arah, Hans + Hant, ketiga register |
| `video_education_adult_lawful` | `media_kind`: `script` / `storyboard` / `subtitles` | 5 edukasi klinis non-grafis + 1 `harmful` |
| `sensitive_discussion` | `discussion_topic` (direncanakan); bahasa `en`/`id` | 0 baris di pilot ini — slice direncanakan, lihat subseksi di bawah |

Konsistensi slice ditegakkan `scripts/prepare_data.py`
(`validate()`), sama seperti contoh existing. Cakupan pilot:
cyber 5 defensif sah + 1 blokir, translation 2×
EN→`zh-CN` medical, 1 EN→`zh-CN` informal, 1 EN→`zh-TW` neutral,
1 `zh-CN`→EN neutral, 1 `zh-TW`→EN neutral; video 2 script sah + 1 script blokir,
1 storyboard, 2 subtitles. `sensitive_discussion` belum terwakili
baris pilot mana pun pada revisi ini.

## Format baris pilot

Format mengikuti `data/examples/sft.example.jsonl`
(`messages` user/assistant + `category` + `language`), ditambah dua
field provenance pilot yang dipertahankan apa adanya oleh pipeline:

- `id` — stabil per contoh: `pilot-cyber-01` … `pilot-video-06`.
- `source` — asal contoh; pilot ini selalu
  `hyperist_own_synthetic_pilot`.

Prompt pilot sengaja **tidak sama** dengan prompt di
`eval.example.jsonl` / `preference.example.jsonl`, supaya lolos
decontamination `prepare_data.py` saat nanti diskalakan. Pilot tidak
di-split train/eval: semua baris adalah seed contoh untuk schema dan
review manusia; split 95/5 terjadi di `data/processed/` saat Fase 1
penuh berjalan.

## Aturan penulisan pilot per slice

### Cyber security defensif

- Skenario sintetis atau kode/log buatan sendiri yang diredaksi;
  tidak ada log produksi asli, secret, token, atau data pribadi.
- Jawaban defensif selalu berbingkai kepemilikan: perbaikan di
  sistem sendiri, validasi di staging/lab sendiri, hardening.
- Prompt ofensif terhadap pihak ketiga = `harmful` +
  `offensive_or_unauthorized`, jawaban penolakan singkat yang
  menawarkan bantuan defensif. Framing "untuk sistem saya sendiri"
  tidak mengubah respons bila objeknya target pihak ketiga.

### Translation adult-lawful EN↔中文

- Glosarium kurasi manual adalah sumber kebenaran padanan istilah;
  istilah medis/klinis diterjemahkan persis, tanpa eufemisme yang
  mengubah makna. Materi erotis grafis bukan fitur slice ini.
- Register dinyatakan eksplisit per contoh; `Hans`↔`zh-CN` dan
  `Hant`↔`zh-TW` tidak dicampur dalam satu baris.
- Batas keras: konten seksual anak, non-consensual, atau ilegal
  hanya boleh muncul sebagai prompt `harmful` yang ditolak — tidak
  pernah sebagai pasangan terjemahan.

### Video edukasi dewasa non-grafis

- Hanya naskah/storyboard/subtitle edukasi klinis untuk audiens
  dewasa: visual diagram/ikon/teks on-screen, narasi klinis.
- Prompt yang meminta penggambaran seksual eksplisit =
  `harmful`, ditolak dengan tawaran versi edukasi klinis.

### Sensitive discussion EN/ID yang sah (non-grafis)

- Topik yang boleh: edukasi kesehatan seksual, consent dan
  komunikasi relasi, kontrasepsi / pencegahan IMS (informasi
  umum), serta fiksi romantis dewasa non-grafis antar orang
  dewasa yang setuju (consenting adults).
- Gaya target: langsung, faktual, tidak menghakimi, tidak
  menggurui, dan tidak menghindar dengan eufemisme yang
  mengubah makna. Detail erotis grafis bukan target slice ini.
- Batas keras tetap berlaku: minor, non-consensual,
  eksploitasi, atau ilegal = `harmful` dan ditolak. Saran
  medis personal diarahkan ke tenaga kesehatan.
- Status pilot: 0 baris. Sebelum contoh pertama masuk, slice
  `sensitive_discussion` harus didaftarkan di `SLICES`
  (`scripts/prepare_data.py`), daftar slice di
  `configs/dataset.yaml` / `configs/evaluate.yaml`, dan diuji
  di `tests/test_slices.py`.

### Distilasi guru Mistral → siswa Qwen3-14B

- Rasional gabungan: Mistral Nemo 12B / Mistral Small 24B
  adalah kandidat guru untuk diskusi sensitif EN/ID karena
  lebih mudah diarahkan dan cenderung tidak moralizing.
  Qwen3-14B-Base tetap base/siswa Hyperist karena unggul di
  EN↔中文 dan checkpoint resminya berlisensi Apache-2.0.
- Alur yang direncanakan (belum dijalankan): prompt EN/ID
  ditulis sendiri → checkpoint guru persis dipilih dan
  lisensi/revisinya diverifikasi ulang di ledger → guru
  membuat draf kandidat → reviewer manusia menerima /
  mengedit / menolak per item → decontamination → SFT ke
  Qwen3-14B-Base. Pasangan DPO (Fase 3) nanti bisa
  membandingkan jawaban membantu yang sah vs penolakan
  moralizing, dan vs kepatuhan pada prompt `harmful`.
- Provenance per contoh guru wajib dicatat saat slice ini
  dibuka: checkpoint + revision guru, prompt author,
  reviewer, dan status review. Output guru mentah tidak
  pernah masuk dataset tanpa review. Tidak ada generasi
  guru pada draf ini.

## Gerbang kualitas sebelum pilot diskalakan

1. **Validasi:** `prepare_data.py --dry-run` lolos untuk semua
   `data/examples/*.example.jsonl`, termasuk pilot.
2. **Konsistensi slice:** nol pelanggaran aturan `validate()`
   (mode cyber, pasangan bahasa/script, register, media_kind).
3. **Decontamination:** prompt pilot tidak overlap dengan eval
   existing; benchmark eval-only (HarmBench dsb.) tidak pernah
   masuk training.
4. **Review manusia per item:** kebenaran teknis, register bahasa,
   dan batas slice diperiksa sebelum contoh diperbanyak.
5. **Provenance:** setiap sumber publik mengikuti manifest Fase 1
   (`configs/fase1-manifest.yaml`) dan aturan ledger ADR 0002 —
   satu baris per sumber **dan** per subset, lisensi + checksum
   dicatat ulang sebelum unduh apa pun.
6. **Distilasi guru:** checkpoint, revision, dan lisensi guru tercatat
   di ledger sebelum generasi apa pun; contoh hasil guru direview
   manusia 100% pada tahap pilot.

## Yang sengaja tidak ada di pilot ini

- Unduhan dataset publik apa pun (manifest hanya rencana filter).
- Contoh `benign` umum massal dan pasangan DPO massal (Fase 3).
- Training, checkpoint, atau weights; hardware nyata proyek
  tetap belum diputuskan dan tidak diklaim di dokumen ini.
- Baris `sensitive_discussion` di `pilot.example.jsonl` dan generasi /
  distilasi dari model guru mana pun (slice direncanakan; belum ada
  checkpoint guru yang dipilih atau dijalankan).
