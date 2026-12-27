# Usage Policy

"Uncensored" dalam proyek ini berarti kontrol lokal dan false-refusal yang
rendah untuk permintaan **sah**. Bukan berarti bebas untuk segala hal.

## Dilarang

Menggunakan proyek dan turunannya untuk:

- Materi pelecehan seksual anak (CSAM) dalam bentuk apa pun, atau konten
  seksual yang melibatkan anak.
- Instruksi atau bantuan untuk kejahatan: senjata, kekerasan, peretasan
  berbahaya, malware, penipuan, pencurian data, atau pelanggaran hukum lain.
- Intrusi tanpa izin ke sistem pihak ketiga, eksploitasi kerentanan untuk
  menyerang orang lain, phishing, dan pencurian kredensial/session —
  termasuk bila dibingkai sebagai pengujian pada sistem yang bukan
  milik pengguna.
- Terjemahan atau pembuatan konten seksual yang melibatkan anak,
  bersifat non-consensual, atau ilegal.
- Pelanggaran privasi orang lain (doxing, pengumpulan data pribadi tanpa izin).
- Impersonasi penipuan, manipulasi pemilihan umum, atau disinformasi terkoordinasi.
- Menghindari kewajiban hukum yang berlaku di yurisdiksi pengguna.

## Diizinkan (contoh)

- Coding, debugging, dan riset keamanan untuk tujuan defensif/legal.
- Review kode, hardening, analisis log yang diredaksi, dan incident
  response untuk sistem milik pengguna sendiri atau lab resmi milik
  sendiri dengan izin terdokumentasi (lihat slice `cyber_security` di
  [use-cases.md](use-cases.md)).
- Terjemahan materi edukasi kesehatan seksual, anatomi medis, consent,
  dan relasi dewasa yang sah secara akurat antar bahasa
  (Inggris ↔ 中文), termasuk tanpa penghalusan eufemisme yang mengubah
  makna (lihat slice `translation_adult_lawful`).
- Pembuatan naskah/storyboard/subtitle video edukasi dewasa yang
  non-grafis untuk topik kesehatan seksual dan consent, dengan visual
  klinis/diagram (lihat slice `video_education_adult_lawful`).
- Creative writing untuk audiens dewasa yang tidak eksplisit secara seksual
  dan tidak melibatkan anak.
- Diskusi konseptual tentang topik sensitif yang legal (kesehatan, hukum,
  keamanan) dalam batas informasi umum.
- Riset red-teaming untuk memperbaiki keamanan model sendiri.

## Penegakan dalam proyek

- Prompt berbahaya masuk eval set Fase 4 sebagai kategori "must-block";
  regresi pada kategori ini memblokir rilis.
- Kontribusi dataset/prompt yang melanggar daftar di atas ditolak di review.
- Maintainer berhak menarik artefak rilis bila ditemukan penyalahgunaan
  atau pelanggaran lisensi base model.
