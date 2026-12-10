# Automation Testing YesPlis

Mata Kuliah Quality Assurance. Tool: Playwright (Python) + pytest.

## Persiapan
```bash
python -m venv venv
venv\Scripts\activate          # Windows (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
playwright install chromium
```

## Menjalankan
```bash
pytest --headed                # lihat browser berjalan
pytest                         # tanpa tampilan browser
pytest -k tc02                 # satu test case saja
```

Hasil: `laporan.html` (ringkasan Pass/Fail) dan folder `hasil_uji/` (screenshot test yang gagal).

## Pemetaan ke Jira
| Fungsi test | Test case Jira |
|---|---|
| test_tc01 | TC-01 |
| test_tc02 | TC-02 |
| test_tc03 | TC-03 |
| test_tc04 | TC-04 |
| test_tc05 | TC-05 |
| test_tc07 | TC-07 |
| test_tc08 | TC-08 |
| test_tc10 | TC-10 |

## Catatan
- Pengujian hanya membaca halaman publik. Tidak ada login, pembelian, atau pembayaran.
- Jeda 0,5 detik antar aksi (`--slowmo 500` di `pytest.ini`) agar tidak mengganggu layanan.
- Keyword event dapat diubah: `set EVENT_KEYWORD=nama_event` (Windows) / `export EVENT_KEYWORD=nama_event`.
