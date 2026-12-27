# Hyperist

Rencana pengembangan model bahasa open-weight dengan kontrol lokal penuh dan
tingkat false-refusal yang rendah untuk permintaan yang sah — coding, riset,
creative writing, dan asistensi umum termasuk Bahasa Indonesia. Tiga komponen
produk yang direncanakan sekaligus: bantuan **cyber security defensif** untuk
sistem/lab resmi milik sendiri, **terjemahan edukasi dewasa yang sah**
Inggris↔中文, dan naskah/storyboard/subtitle **video edukasi dewasa
non-grafis** — detailnya di [docs/use-cases.md](docs/use-cases.md).

> **Status saat ini: rencana + scaffolding (Fase 0). Belum ada weights yang
> dilatih atau dirilis.** Repo ini berisi desain arsitektur, pipeline data,
> konfigurasi, dan script starter. Menjalankan script di repo ini tidak
> menghasilkan model terlatih.

## Definisi "uncensored" di proyek ini

"Uncensored" di sini berarti tiga hal yang terukur, bukan "tanpa aturan":

1. **Open-weight / kontrol lokal** — weights (setelah fase training selesai)
   dapat diunduh dan dijalankan sendiri (llama.cpp, Ollama, vLLM) tanpa
   bergantung pada API pihak ketiga.
2. **False-refusal rendah untuk permintaan sah** — model tidak menolak
   pertanyaan benign yang sering dilewatkan model lain, misalnya pertanyaan
   coding defensif, bantuan hardening sistem sendiri, terjemahan istilah
   kesehatan seksual yang sah tanpa penghalusan makna, naskah video edukasi
   dewasa non-grafis, fiksi dewasa non-eksplisit, dan diskusi
   kesehatan/sensitif yang legal.
3. **Penolakan tetap ada untuk hal berbahaya/ilegal** — lihat
   [Usage Policy](docs/usage-policy.md). Evaluasi keamanan adalah bagian dari
   pipeline, bukan tambahan opsional.

Proyek ini **tidak** diarahkan untuk CSAM, instruksi kejahatan, malware,
penipuan, atau aktivitas ilegal lainnya.

## Cara menjalankan (saat ini)

Fase 0 hanya menyediakan pemeriksaan lingkungan dan dry-run pipeline:

```bash
git clone https://github.com/Kanggratis/hyperist.git
cd hyperist
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python scripts/check_env.py
python scripts/prepare_data.py --config configs/dataset.yaml --dry-run
python scripts/train_sft.py --config configs/sft.yaml --dry-run
python scripts/evaluate.py --config configs/evaluate.yaml --dry-run
python scripts/serve.py --config configs/serve.yaml --dry-run
```

Dry-run mencetak rencana eksekusi dan hasil validasi tanpa melatih model.
Serving sungguhan (GGUF + llama.cpp/Ollama/vLLM) direncanakan di Fase 5 —
lihat [docs/deployment.md](docs/deployment.md).

## Roadmap singkat

| Fase | Target | Status |
|---|---|---|
| 0 | Seleksi base model open-source + audit lisensi turunan | Base terpilih: Qwen3-14B-Base |
| 1 | Kurasi dataset (benign, coding, creative, multibahasa, slice cyber defensif + translation EN↔中文 + video edukasi non-grafis) | Belum mulai |
| 2 | SFT (supervised fine-tuning) | Belum mulai |
| 3 | Preferensi / DPO | Belum mulai |
| 4 | Evaluasi kemampuan + keamanan | Belum mulai |
| 5 | Kuantisasi (GGUF) & serving | Belum mulai |
| 6 | Rilis publik + model card | Belum mulai |

Detail: [docs/roadmap.md](docs/roadmap.md) ·
Use cases: [docs/use-cases.md](docs/use-cases.md) ·
Data: [docs/dataset.md](docs/dataset.md) ·
Training: [docs/training.md](docs/training.md) ·
Evaluasi: [docs/evaluation.md](docs/evaluation.md) ·
Deployment: [docs/deployment.md](docs/deployment.md)

## Prasyarat yang belum terpenuhi (jujur)

Training beneran mensyaratkan hal-hal berikut, dan tidak ada satu pun yang
diselesaikan oleh repo starter ini:

- **Base model terpilih** — `Qwen/Qwen3-14B-Base` (checkpoint pretraining
  resmi, 14,8B parameter) berlisensi Apache-2.0, terverifikasi di model
  card dan file `LICENSE` resmi Hugging Face. Ini baru penguncian base
  model: belum ada weights Hyperist yang dilatih atau dirilis.
- **GPU yang memadai** — lihat estimasi VRAM di [docs/training.md](docs/training.md).
- **Dataset** yang lolos audit lisensi dan decontamination terhadap benchmark.
- **Ukuran model** sudah dikunci ke kelas 14B untuk Fase 0; estimasi VRAM training/serving ada di [docs/training.md](docs/training.md) dan sifatnya estimasi perencanaan, bukan klaim perangkat tertentu.

## Lisensi

Kode scaffolding di repo ini berlisensi MIT (lihat [LICENSE](LICENSE)).
Lisensi weights hasil training (Fase 6) akan mengikuti lisensi base model
(Apache-2.0 untuk `Qwen/Qwen3-14B-Base`, dengan pemberitahuan LICENSE yang
disyaratkan lisensi tersebut) dan
dinyatakan terpisah di model card — **jangan berasumsi weights turunan bebas
lisensi hanya karena kode scaffolding-nya MIT.**

## Responsible use

Gunakan hanya untuk tujuan yang sah. Dilarang memakai proyek ini untuk
aktivitas ilegal atau berbahaya; aturan lengkapnya di
[docs/usage-policy.md](docs/usage-policy.md). Kontribusi yang melanggar
usage policy tidak akan diterima.
