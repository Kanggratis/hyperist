# Keputusan 0001 — Base model: Qwen3-14B-Base

Tanggal verifikasi: 27 Desember 2026 · Status: dipilih untuk Fase 0

## Keputusan

Base model Hyperist dikunci ke checkpoint pretraining resmi
**`Qwen/Qwen3-14B-Base`** (org Qwen di Hugging Face), dan dicatat di
`configs/base.yaml` serta `configs/sft.yaml`.

## Verifikasi di sumber resmi

Diperiksa langsung dari Hugging Face (org `Qwen`):

- Model card `Qwen/Qwen3-14B-Base`: `license: apache-2.0`; file `LICENSE`
  di repo checkpoint tersebut adalah teks Apache License 2.0.
- API model Hugging Face: tidak privat, tidak gated; tag
  `license:apache-2.0`; arsitektur `Qwen3ForCausalLM` (`model_type: qwen3`).
- Revision saat penguncian: `0b0bd3732e2c374d483664439ea334928b65f304`.
- Model card menyatakan: training stage **Pretraining**, 14,8B parameter
  total (13,2B non-embedding), 40 layer, konteks native 32.768. Total
  parameter safetensors dari API: 14.768.307.200.

Sumber: <https://huggingface.co/Qwen/Qwen3-14B-Base> ·
<https://huggingface.co/Qwen/Qwen3-14B-Base/blob/main/LICENSE>

## Mengapa checkpoint `-Base`, bukan `Qwen3-14B`

Model card `Qwen/Qwen3-14B` menyatakan training stage-nya
**Pretraining & Post-training** (varian instruct/hybrid thinking) dan
menyebut `base_model: Qwen/Qwen3-14B-Base`. Hyperist membentuk perilaku
SFT/DPO sendiri (termasuk target false-refusal untuk permintaan sah),
jadi titik awal yang benar adalah checkpoint pretraining-nya.
`Qwen/Qwen3-14B` tetap bisa dipakai nanti sebagai pembanding evaluasi
atau guru, bukan sebagai base rilis.

## Implikasi lisensi

Apache-2.0 mengizinkan fine-tuning dan redistribusi turunan dengan
pemberitahuan lisensi/notice yang disyaratkan. Kode scaffolding repo ini
tetap MIT; weights turunan Fase 6 akan dinyatakan mengikuti Apache-2.0
di model card dan dirilis dengan salinan lisensi base-nya. Ini catatan
perencanaan proyek, bukan nasihat hukum — file `LICENSE` checkpoint
wajib dicek ulang pada saat rilis.

## Estimasi hardware (eksplisit: estimasi, bukan klaim perangkat)

Angka berikut adalah estimasi perencanaan untuk model 14,8B, **bukan**
klaim bahwa perangkat tertentu dimiliki atau tersedia untuk proyek ini,
dan bukan jaminan (kebutuhan nyata bergantung pada panjang sequence,
batch size, optimizer, dan kernel):

| Kebutuhan | Estimasi perencanaan |
|---|---|
| Weights bf16 untuk inferensi | ~29,6 GB (14,8B × 2 byte) |
| Full fine-tune (AdamW, bf16) | ~240–300 GB VRAM total (multi-GPU) |
| QLoRA 4-bit | ~18–30 GB; perencanaan awal 1 GPU 24–32 GB dengan gradient checkpointing |
| Serving GGUF Q4_K_M | Artefak ~9 GB; RAM/VRAM perencanaan sekitar 16 GB ke atas |

Detail tabelnya di [docs/training.md](../training.md).

## Konsekuensi untuk repo

- `configs/base.yaml` dan `configs/sft.yaml` menunjuk checkpoint yang sama.
- `configs/dpo.yaml` tetap mulai dari checkpoint SFT Fase 2 (`sft_checkpoint`
  masih null), bukan langsung dari base mentah.
- Belum ada weights Hyperist yang dilatih, diunduh, atau dirilis oleh
  keputusan ini — hanya penguncian seleksi base model Fase 0.
