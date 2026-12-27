# Deployment

Status: **belum ada artefak model untuk di-serve.** Dokumen ini rencana
Fase 5 setelah Fase 4 lolos.

## Target serving lokal

| Jalur | Cocok untuk | Artefak |
|---|---|---|
| llama.cpp | CPU/GPU konsumen, offline penuh | GGUF (Q4_K_M default) |
| Ollama | Pengalaman "satu perintah jalan" | GGUF + Modelfile |
| vLLM | Throughput API/server | Weights HF / AWQ/GPTQ |

## Kuantisasi

- Default rencana: **GGUF Q4_K_M** (keseimbangan ukuran/kualitas). Untuk
  base 14,8B Hyperist, estimasi perencanaan artefaknya sekitar 9 GB dengan
  kebutuhan RAM/VRAM sekitar 16 GB ke atas; angka ini estimasi dan wajib
  diverifikasi di Fase 5.
- Setiap kuantisasi dievaluasi ulang ringan (false-refusal + smoke test)
  karena kuantisasi dapat mengubah perilaku penolakan.

## Alur rilis artefak

1. Checkpoint terpilih dari Fase 4 → konversi HF → GGUF.
2. Uji bersih: mesin tanpa weights lain, ikuti model card dari nol.
3. Terbitkan artefak + checksum (SHA-256) + model card di Fase 6.
4. Tarik artefak hanya bila ditemukan pelanggaran lisensi/usage policy
   yang serius — dan catat alasannya secara publik.

## Script

`scripts/serve.py --dry-run` mencetak perintah serving yang direncanakan
dari `configs/serve.yaml` per engine. Dengan `--execute`, script hanya
memeriksa binary engine tersedia; ia tidak mengunduh weights apa pun.
