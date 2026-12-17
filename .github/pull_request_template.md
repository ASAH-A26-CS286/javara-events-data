## Ringkasan Perubahan
<!-- Jelaskan tujuan PR, issue/PR terkait, dan berkas utama yang berubah. -->
- **Terkait:**
- **Berkas berubah:**

## Checklist Kualitas Wajib
- [ ] `ruff check .` dan `ruff format --check .` lulus dengan 0 temuan
- [ ] `pytest -q` lulus 100%
- [ ] `python scripts/validate_data_contract.py` keluar dengan kode `0`
- [ ] Reproducibility check (`generate_*`, `assess_data.py`, `clean_data.py`) menghasilkan `git diff --exit-code -- data/` = `0`
- [ ] Tidak ada credential, API key, token, atau data pribadi nyata (PII)
- [ ] `README.md` / dokumentasi terkait diperbarui bila perlu
