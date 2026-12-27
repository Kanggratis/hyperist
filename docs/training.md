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

1. **SFT** dari base model terpilih `Qwen/Qwen3-14B-Base` — `configs/sft.yaml` (samakan dengan `configs/base.yaml`).
2. Smoke evaluation (Fase 4) pada checkpoint SFT.
3. **DPO** dengan pasangan chosen/rejected — `configs/dpo.yaml`.
4. Evaluasi ulang penuh; bandingkan base vs SFT vs DPO.

## Kebutuhan hardware (estimasi realistis)

| Ukuran model | Full FT (AdamW, bf16) | QLoRA 4-bit | Catatan |
|---|---|---|---|
| 7B–9B | ~120–180 GB VRAM total | ~10–16 GB | Referensi pembanding dari rencana awal |
| 14B (14,8B total; base Hyperist) | ~240–300 GB VRAM total | ~18–30 GB | Estimasi perencanaan QLoRA: 1 GPU 24–32 GB dengan gradient checkpointing |
| 32B | ~500+ GB | ~40–65 GB | Di luar target awal |

Angka adalah **estimasi perencanaan** (weights + optimizer + gradien +
activation; kebutuhan nyata bergantung pada panjang sequence, batch size,
optimizer, dan kernel), bukan jaminan — dan bukan klaim tentang perangkat
apa pun yang dimiliki atau tersedia untuk proyek ini. Base Hyperist
dikunci ke `Qwen/Qwen3-14B-Base` (14,8B total, konteks native 32.768);
alasan dan audit lisensinya di
[docs/decisions/0001-base-model-qwen3-14b-base.md](decisions/0001-base-model-qwen3-14b-base.md).

## Script

Semua script berada dalam mode **dry-run secara default**: tanpa flag
`--execute`, script hanya memvalidasi config, memeriksa lingkungan, dan
mencetak rencana. Base model sudah dikunci di Fase 0 (lihat di atas), dan
flag konfirmasi audit lisensi tetap wajib pada `--execute`; tetapi
integrasi training sungguhan (TRL) belum diimplementasikan pada
scaffolding ini — flag `--execute` pada `train_sft.py` / `train_dpo.py`
sengaja berhenti dengan pesan yang jelas sampai saat itu, agar tidak ada
yang mengira model sudah terlatih padahal belum.

## Reproducibility

- Seed, versi library, dan config final ditulis ke setiap direktori run.
- Checkpoint hanya dipromosikan ke evaluasi bila config-nya tercatat.
- Dilarang menaikkan angka evaluasi dengan mengganti benchmark di tengah
  jalan tanpa mencatatnya sebagai perubahan metodologi.
