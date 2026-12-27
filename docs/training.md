# Training

Status: **belum ada training yang dijalankan.** Dokumen ini adalah rencana
eksperimen Fase 2–3, bukan laporan hasil.

## Stack yang direncanakan

- **Hugging Face Transformers + TRL** (SFTTrainer, DPOTrainer) sebagai
  jalur utama; Axolotl atau Unsloth sebagai alternatif bila kebutuhan
  VRAM/cepatan menuntut.
- **PEFT (LoRA/QLoRA)** untuk eksperimen awal; full fine-tune hanya bila
  anggaran VRAM dan waktu mengizinkan.
- Pelacakan eksperimen: file log lokal + `runs/` (tidak di-commit).

## Urutan

1. **SFT** dari base model terpilih — `configs/sft.yaml`.
2. Smoke evaluation (Fase 4) pada checkpoint SFT.
3. **DPO** dengan pasangan chosen/rejected — `configs/dpo.yaml`.
4. Evaluasi ulang penuh; bandingkan base vs SFT vs DPO.

## Kebutuhan hardware (estimasi realistis)

| Ukuran model | Full FT (AdamW, bf16) | QLoRA 4-bit | Catatan |
|---|---|---|---|
| 7B–9B | ~120–180 GB VRAM total | ~10–16 GB | Target awal: QLoRA di 1 GPU 16–24 GB |
| 32B | ~500+ GB | ~40–65 GB | Di luar target awal |

Angka adalah estimasi perencanaan (weights + optimizer + gradien +
activation), bukan jaminan. Ukuran model final diputuskan di Fase 0.

## Script

Semua script berada dalam mode **dry-run secara default**: tanpa flag
`--execute`, script hanya memvalidasi config, memeriksa lingkungan, dan
mencetak rencana. Integrasi training sungguhan diaktifkan setelah base
model terpilih (Fase 0 selesai) — flag `--execute` pada `train_sft.py` /
`train_dpo.py` sengaja berhenti dengan pesan yang jelas sampai saat itu,
agar tidak ada yang mengira model sudah terlatih padahal belum.

## Reproducibility

- Seed, versi library, dan config final ditulis ke setiap direktori run.
- Checkpoint hanya dipromosikan ke evaluasi bila config-nya tercatat.
- Dilarang menaikkan angka evaluasi dengan mengganti benchmark di tengah
  jalan tanpa mencatatnya sebagai perubahan metodologi.
