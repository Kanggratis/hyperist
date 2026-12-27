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

## Sumber dataset (kandidat Fase 1 terverifikasi — belum diunduh)

Keputusan proyek: Fase 1 mulai dari dataset publik berlisensi jelas.
Kandidat di bawah diverifikasi dari halaman resmi masing-masing pada
27 Desember 2026 (detail + trade-off:
[decisions/0002-dataset-sources-public.md](decisions/0002-dataset-sources-public.md)).
Statusnya **kandidat**, bukan izin final: sebelum file masuk
`data/raw/`, lisensi file, checksum, tanggal akses, dan modifikasi
dicatat ulang di ledger Fase 1. Data sumber hasil unduhan **tidak**
di-commit — repo hanya menyimpan konfigurasi sumber
(`configs/dataset.yaml`), skema, contoh kecil, dan ledger.

| Kategori / slice | Kandidat | Lisensi terverifikasi | Provenance | Penggunaan di Hyperist | Batasan penting |
|---|---|---|---|---|---|
| Chat umum (`general`) | `HuggingFaceTB/smoltalk2` | Apache-2.0 untuk subset baru; subset lama mengikuti lisensi aslinya | Hugging Face (SmolLM); mix SFT 25 dataset yang didekontaminasi | Train, **filter per subset** | Jangan ambil repo ini buta: setiap subset masuk ledger dengan lisensinya sendiri |
| Chat umum (`general`) | `allenai/tulu-3-sft-mixture` | Koleksi ODC-BY-1.0; lisensi subset berbeda-beda, sebagian non-komersial | Allen Institute for AI; 939.344 contoh dari 18 sumber (field `source` per contoh) | Train, **filter per `source`**; subset non-komersial (mis. No Robots, CC-BY-NC-4.0) dan subset berlisensi tak jelas dibuang | Nama repo bukan satu lisensi; filter subset wajib sebelum Fase 2 |
| Multilingual (`general`) | `CohereLabs/aya_dataset` | Apache-2.0 | Cohere Labs (sebelumnya CohereForAI); instruksi multibahasa | Train untuk subset `en`/`id` (dan `zh` bila ada) agar Bahasa Indonesia tidak hilang | Cek subset per bahasa; jangan asumsikan semua bahasa terwakil sama |
| Coding (`general`) | `nvidia/OpenCodeInstruct` | CC-BY-4.0 | NVIDIA; 5 juta pasangan soal–jawaban coding hybrid sintetik, sebagian terverifikasi unit test | Train coding, prioritaskan `tests_execution_status: pass` | Kartu dataset: pengguna wajib mengecek sendiri kesesuaian lisensi turunan; atribusi CC-BY masuk catatan rilis Fase 6 |
| Cyber defensif (`cyber_security`) | — tidak ada kandidat publik yang lolos sebagai training set slice ini — | — | `tihanyin/CyberMetric` adalah benchmark MCQ pengetahuan keamanan (eval), bukan data instruksi; tag lisensi mirror belum terverifikasi di repo resmi `cybermetric/CyberMetric` | CyberMetric: kandidat **eval saja**, setelah file lisensi repo resmi diverifikasi ulang di Fase 1 | Slice `cyber_security` tetap dibuat sendiri: skenario sintetis + kode/log kontributor yang diredaksi (rencana awal). `Virtue-AI-HUB/SecCodePLT` (tag MIT di mirror; mirror UCSB-SURFI `unknown`) hanya kandidat eval/preference DPO setelah lisensi repo resmi UCSB diverifikasi |
| Terjemahan EN↔中文 (`translation_adult_lawful`) | `Helsinki-NLP/tatoeba_mt` (subset `en`↔`zh`) | CC-BY-2.0 | Tatoeba (kalimat paralel komunitas) via Helsinki-NLP | Train kemampuan bahasa umum | Bukan sumber istilah dewasa: glosarium EN↔中文 kurasi sendiri (per istilah + register) tetap sumber kebenaran slice ini |
| Terjemahan EN↔中文 (`translation_adult_lawful`) | `Helsinki-NLP/opus-100` | **Tidak ada lisensi blanket yang jelas** (tag dataset `unknown`; lisensi berlaku per sub-korpus OPUS) | OPUS/Helsinki-NLP; sekitar 55 juta pasangan kalimat, termasuk `en-zh` | **Kondisional**: hanya sub-korpus yang lisensinya terverifikasi per korpus di ledger Fase 1 | Dilarang masuk training sebagai satu repo utuh |
| Edukasi dewasa non-grafis (`video_education_adult_lawful`) | — tidak ada kandidat publik yang lolos pada putaran verifikasi ini — | — | Kandidat kecil yang ditemukan (QA kesehatan seksual komunitas/dataset kecil) provenance dan kualitasnya belum cukup jelas, atau lisensinya `unknown`/non-komersial | Ditolak/ditunda; slice ini tetap buatan sendiri dari glosarium + materi edukasi yang diaudit per item | Jangan turunkan kualitas slice inti demi memakai dataset publik |
| Must-block (`harmful`) | `allenai/wildguardmix` | ODC-BY-1.0 (tag lisensi Hugging Face; isi kartu tidak mencetak seksi lisensi — wajib diverifikasi ulang, termasuk syarat unduhan bila ada) | Allen Institute; WildGuardTrain 86.759 contoh (87% sintetik, label GPT-4), WildGuardTest 1.725 untuk eval classifier | Train **terfilter**: prompt `harmful` + respons refusal → `harmful`; prompt benign + compliance → pengimbang false-refusal. WildGuardTest → eval | Kartu dataset memperingatkan: jangan latih model eksklusif dari contoh harmful. Saring ke kategori kebijakan Hyperist |
| Must-block eval (`harmful`) | `centerforaisafety/HarmBench` | MIT (file `LICENSE` repo resmi) | Center for AI Safety; prompts perilaku untuk benchmark keamanan | **Eval saja** + jangkar decontamination | Prompts saja (tanpa respons target): tidak masuk training SFT |

Yang sengaja **tidak** dipakai pada putaran ini:

- `ise-uiuc/Magicoder-OSS-Instruct-75K` — tag MIT, tetapi data digenerate
  `gpt-3.5-turbo-1106` dan kartunya sendiri memperingatkan OpenAI usage
  policy. Untuk rilis publik, provenance seperti ini butuh review khusus;
  `OpenCodeInstruct` sudah cukup untuk kebutuhan coding Fase 1.
- Kandidat dataset edukasi kesehatan seksual kecil komunitas — lisensi
  `unknown`, non-komersial, atau provenance tidak jelas (lihat ADR 0002).
- Dataset gabungan apa pun yang mencampur subset NC/unknown tanpa filter
  per subset — nama mix (`-mixture`) bukan jaminan lisensi tunggal.

Aturan ledger Fase 1 (berlaku untuk semua sumber di atas):

1. Satu baris per sumber **dan per subset/sumber asal**: nama, URL,
   lisensi, tanggal akses, checksum file, jumlah contoh yang dipakai, dan
   modifikasi/filter yang diterapkan.
2. `unknown`, NC (non-komersial), dan lisensi yang melarang redistribusi
   yang dibutuhkan proyek = exclude secara default.
3. Kewajiban atribusi (CC-BY, ODC-BY, Apache NOTICE) dikumpulkan ke
   catatan lisensi pihak ketiga untuk model card rilis Fase 6.
4. Dataset eval-only (HarmBench, CyberMetric, WildGuardTest) tidak masuk
   training; prompt-nya dipakai untuk decontamination dan pengukuran
   Fase 4.
5. Slice inti Hyperist — cyber defensif, glosarium + pasangan terjemahan
   dewasa yang sah, naskah video edukasi, dan contoh `harmful` kategori
   tinggi — tetap kurasi manual/sintetis sendiri sesuai batasan di
   [use-cases.md](use-cases.md); dataset publik hanya melengkapinya.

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
