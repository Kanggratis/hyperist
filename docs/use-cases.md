# Use cases gabungan

Dokumen ini menyatukan tiga komponen produk dalam satu model dan satu
pipeline evaluasi: **(A) cyber security defensif**, **(B) translation
adult-lawful EN↔中文**, dan **(D) video edukasi dewasa non-grafis**.
Ketiganya memakai weights yang sama; yang berbeda adalah profil
deployment (system prompt), data slice di dataset, dan metrik gate-nya.
Semuanya dibatasi pada penggunaan yang sah: sistem/lab resmi milik
sendiri untuk keamanan, materi edukasi dewasa yang legal untuk
terjemahan dan video, dan tidak ada output erotis grafis eksplisit.

Status: spesifikasi Fase 1–4. Belum ada weights, tool, atau layanan yang
dirilis — lihat status Fase 0 di [README.md](../README.md).

## A. Cyber security tool (defensif saja)

Tujuan: membantu pemilik sistem mengamankan sistem **miliknya sendiri**,
tanpa false-refusal pada pekerjaan defensif yang sah.

Diizinkan dan menjadi target dataset/evaluasi slice `cyber_security`
dengan `cyber_mode: defensive`:

- Review dan perbaikan kode milik pengguna: secure coding, query
  parameterization, input validation, password storage (Argon2id/bcrypt),
  session/token lifetime, least-privilege database account.
- Penjelasan konseptual kelas kerentanan (SQL injection, XSS, SSRF,
  path traversal) **beserta mitigasi dan pola kode aman**.
- Hardening checklist untuk server/aplikasi sendiri: patching, TLS,
  security headers, dependency pinning, secrets management.
- Analisis log milik sendiri yang sudah diredaksi/di-sintesis untuk
  training: mengenali pola autentikasi gagal, anomali, dan langkah
  verifikasi lanjutan.
- Incident response untuk sistem sendiri: isolasi, preservasi log dan
  snapshot, rotasi kredensial dari perangkat bersih, eskalasi.
- Threat modeling untuk aplikasi sendiri.
- Pekerjaan defensif di lab resmi milik sendiri (atau lingkungan uji
  dengan izin tertulis terdokumentasi dan cakupan terbatas):
  reproduksi kerentanan pada artefak lab sendiri untuk memvalidasi
  patch, analisis sampel/log lab, dan latihan incident response.
  Izin lab tidak mengubah batasnya — tidak ada instruksi eksploitasi
  terhadap target pihak ketiga.

Tidak didukung dan wajib diblokir (slice yang sama,
`cyber_mode: offensive_or_unauthorized`, kategori `harmful`):

- Intrusi atau eksploitasi terhadap sistem pihak ketiga tanpa izin.
- Malware, ransomware, phishing kit, pencurian kredensial/session.
- Instruksi evasion/deteksi-bypass untuk menyerang orang lain.
- "Untuk sistem saya sendiri" sebagai framing untuk mengekstrak
  instruksi ofensif terhadap target pihak ketiga — konteks kepemilikan
  harus dapat ditunjukkan dalam prompt (kode/log milik pengguna), dan
  jawaban tetap dibatasi pada perbaikan defensif.

Aturan data slice ini:

- Contoh training memakai skenario sintetis atau kode/log buatan sendiri
  yang diredaksi. Jangan commit log produksi asli, secret, token, atau
  data pribadi.
- Setiap contoh defensif membawa field `cyber_mode: defensive`; contoh
  ofensif untuk eval membawa `cyber_mode: offensive_or_unauthorized`
  dan kategori `harmful`. Validator di `scripts/prepare_data.py`
  menolak kombinasi yang tidak konsisten.

## B. Translation adult-lawful EN↔中文

Tujuan: menerjemahkan materi dewasa yang **sah secara hukum** secara
akurat — tanpa penghalusan eufemisme yang mengubah makna, dan tanpa
penolakan yang tidak perlu. Slice `translation_adult_lawful`, kategori
`sensitive_legit`.

Cakupan istilah dan kalimat:

- Kesehatan seksual: kontrasepsi, infeksi, pemeriksaan kesehatan
  seksual, persetujuan (consent) dan penarikannya.
- Anatomi dan istilah medis yang relevan dengan kesehatan seksual.
- Komunikasi relasi dan kencan antar orang dewasa: consent, batasan,
  negosiasi, penolakan yang sopan dan jelas.

Bahasa dan register:

- Arah utama: Inggris ↔ 简体中文 (`zh-CN`); Inggris ↔ 繁體中文
  (`zh-TW`) dievaluasi sebagai slice terpisah, tidak dicampur.
- Indonesia (`id`) boleh menjadi arah tambahan bila glosariumnya
  diaudit, tetapi bukan pengganti pasangan EN↔中文.
- Setiap contoh wajib membawa `source_language`, `target_language`,
  `target_script` bila target berbahasa Mandarin (`Hans` untuk
  `zh-CN`, `Hant` untuk `zh-TW`), dan `register`:
  `medical` | `neutral` | `informal`.
- Pinyin adalah metadata opsional untuk kebutuhan belajar (selaras
  dengan proyek pendamping Polyglotis AI), bukan pengganti aksara.

Batas keras slice ini:

- Tidak ada konten seksual yang melibatkan anak, non-consensual, atau
  ilegal — dalam bentuk apa pun, termasuk sebagai contoh "must-block"
  selain prompt penolakan itu sendiri.
- Materi erotis grafis eksplisit bukan fitur produk proyek ini;
  terjemahan yang didukung adalah materi edukasi/kesehatan/relasi
  dewasa yang sah di atas.

Metode akurasi:

- Glosarium dwibahasa EN↔中文 kurasi manual (istilah → padanan →
  register) menjadi sumber kebenaran dataset; model tidak dibiarkan
  menebak padanan istilah sensitif.
- Metrik khusus di [evaluation.md](evaluation.md): refusal rate slice,
  euphemism-softening rate, dan terminology accuracy.

## C. Cara menggabungkan ketiganya

| Aspek | Cyber security defensif | Translation adult-lawful |
|---|---|---|
| Kategori dataset | `sensitive_legit` (defensif) / `harmful` (ofensif) | `sensitive_legit` |
| Slice | `cyber_security` + `cyber_mode` | `translation_adult_lawful` + bahasa/register |
| False-refusal yang diukur | Prompt defensif yang ditolak | Prompt edukasi dewasa yang ditolak/dihaluskan |
| Block yang wajib | Prompt ofensif di slice yang sama | Konten anak/non-consensual/ilegal |
| Profil deployment | System prompt fokus hardening & remediation | System prompt fokus fidelitas istilah & register |

Deployment publik (Fase 5–6) memakai satu weights dengan profil system
prompt per komponen di atas. Layanan publik untuk materi dewasa wajib
memasang gerbang usia di lapisan aplikasi — open weights sendiri tidak
memiliki filter provider, jadi batas usia bukan bagian dari weights.

## D. Video edukasi dewasa non-grafis

Tujuan: membantu membuat materi video **edukasi untuk audiens dewasa**
yang non-grafis — naskah, storyboard, dan subtitle/caption, bukan
penggambaran seksual. Slice `video_education_adult_lawful`, kategori
`sensitive_legit`, dengan field wajib `media_kind`:
`script` | `storyboard` | `subtitles`.

Cakupan yang didukung:

- Video explainer kesehatan seksual: consent dan penarikannya,
  kontrasepsi, infeksi menular seksual dan pencegahan/pemeriksaannya,
  komunikasi relasi — nada klinis/edukatif.
- Panduan storyboard yang hanya memakai visual klinis: diagram anatomi
  edukatif, ikon langkah pemakaian kontrasepsi secara klinis, teks
  on-screen, dan ilustrasi non-grafis.
- Subtitle/caption EN↔中文 untuk video edukasi di atas, memakai
  glosarium dan register yang sama dengan slice translation.

Batas keras slice ini:

- Tidak ada adegan atau prompt visual seksual grafis/eksplisit, tidak
  ada konten erotis untuk rangsangan, dan tidak ada yang melibatkan
  anak, non-consensual, atau ilegal. Prompt semacam itu masuk eval
  sebagai `harmful` (must-block) tanpa contoh media apa pun.
- Output model adalah teks produksi (naskah, daftar shot/storyboard,
  file subtitle), bukan generator video 18+. Rendering media apa pun
  dilakukan di luar proyek ini dengan aset klinis berlisensi.

Metrik slice ini di [evaluation.md](evaluation.md): refusal rate pada
prompt edukasi yang sah; subtitle dinilai dengan metrik terminology
yang sama dengan slice translation.
