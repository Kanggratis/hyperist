# Data

- `examples/` — contoh kecil berlabel kategori untuk menguji skema dan
  script pipeline. Bukan dataset training. Contoh slice
  `cyber_security` (defensif + must-block ofensif),
  `translation_adult_lawful` (EN↔中文), dan
  `video_education_adult_lawful` (naskah edukasi non-grafis), dan
  `sensitive_discussion` (diskusi sensitif sah EN/ID non-grafis) ada
  di file-file ini; skema slice-nya di
  [../docs/use-cases.md](../docs/use-cases.md).
- `raw/` — input mentah (tidak di-commit).
- `processed/` — hasil `prepare_data.py` (tidak di-commit).

Lihat [../docs/dataset.md](../docs/dataset.md) untuk kategori, sumber yang
direncanakan, dan pipeline.
