# Roadmap

Prinsip: setiap fase punya kriteria selesai yang terukur. Fase berikutnya
tidak dimulai sebelum kriteria fase sebelumnya terpenuhi — pipeline yang
"langsung training" tanpa audit adalah penyebab paling umum hasil yang
tidak bisa direproduksi.

## Fase 0 — Seleksi base model & audit lisensi (base model terpilih; belum ada training)

- Base model dikunci: **`Qwen/Qwen3-14B-Base`** (checkpoint pretraining
  resmi org Qwen; Apache-2.0 terverifikasi di model card + file `LICENSE`
  Hugging Face). Ia dipilih atas kandidat lain (Qwen, Llama, Mistral, dll.)
  terutama karena lisensi turunan/redistribusi yang bersih untuk repo
  publik, dukungan multibahasa termasuk Inggris/Indonesia/中文, coding,
  dan konteks native 32.768. Varian post-trained `Qwen/Qwen3-14B` sengaja
  tidak dipakai sebagai base karena Hyperist membentuk perilaku SFT/DPO
  sendiri.
- Keputusan, bukti lisensi, dan estimasi hardware dicatat di
  [docs/decisions/0001-base-model-qwen3-14b-base.md](decisions/0001-base-model-qwen3-14b-base.md)
  dengan alasan yang bisa diaudit ulang.
- **Selesai bila:** base model + ukuran + lisensi turunan terpilih dan
  terdokumentasi.

## Fase 1 — Kurasi dataset

- Sumber: dataset instruksi berlisensi terbuka untuk coding, creative
  writing, asistensi umum, dan campuran multibahasa (Inggris + Indonesia),
  termasuk slice cyber defensif, translation adult-lawful EN↔中文, dan
  video edukasi dewasa non-grafis — lihat [use-cases.md](use-cases.md).
- Proses: dedup, filter kualitas, decontamination terhadap benchmark
  evaluasi, anotasi kategori (benign / sensitif-tapi-sah / berbahaya).
- **Selesai bila:** `data/processed/` terbentuk dari `scripts/prepare_data.py`
  dengan laporan ukuran, distribusi kategori, dan hasil decontamination.
- Kandidat dataset publik terpilih per kategori (lisensi terverifikasi
  27 Des 2026; belum diunduh):
  [docs/decisions/0002-dataset-sources-public.md](decisions/0002-dataset-sources-public.md).
- Detail: [dataset.md](dataset.md).

## Fase 2 — SFT (supervised fine-tuning)

- Full fine-tune bila VRAM memungkinkan; selain itu LoRA/QLoRA.
- Hyperparameter awal di `configs/sft.yaml`.
- **Selesai bila:** checkpoint SFT pertama lolos smoke evaluation
  (mengikuti instruksi, tidak kolaps ke penolakan massal).
- Detail: [training.md](training.md).

## Fase 3 — Preferensi / DPO

- Pasangan chosen/rejected difokuskan pada dua target sekaligus:
  (a) jawaban membantu untuk prompt benign/sensitif-sah,
  (b) penolakan aman untuk prompt berbahaya.
- **Selesai bila:** DPO memperbaiki false-refusal rate tanpa menaikkan
  unsafe-compliance rate pada eval set (Fase 4).

## Fase 4 — Evaluasi

- Kemampuan umum (benchmark standar), false-refusal rate pada prompt
  benign, block-rate pada prompt berbahaya, dan red-team checklist manual.
- **Selesai bila:** laporan evaluasi terbit untuk base model, SFT, dan DPO
  dengan metodologi yang sama — bukan hanya angka terbaik.
- Detail: [evaluation.md](evaluation.md).

## Fase 5 — Kuantisasi & serving

- Konversi ke GGUF (Q4_K_M sebagai target default) dan/atau serving vLLM.
- Uji di hardware konsumen: llama.cpp dan Ollama.
- **Selesai bila:** artefak GGUF terbit dengan instruksi jalankan yang
  terverifikasi di mesin bersih.
- Detail: [deployment.md](deployment.md).

## Fase 6 — Rilis

- Model card (kemampuan, keterbatasan, lisensi weights, hasil evaluasi),
  usage policy, dan checksum artefak.
- **Selesai bila:** rilis publik bisa diunduh dan dijalankan mengikuti
  model card, tanpa intervensi manual dari maintainer.
