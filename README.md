# I-6 · Simulasi Page Replacement dan Analisis Virtual Memory

Kepingan puzzle **#9** untuk modul Proyek UAS Mata Kuliah Sistem Operasi (USA-WP2260110).

- **Nama:** Padli Badzara Hanurbara
- **NIM:** 250660121036
- **Kelas / Tema:** Kelas D (IF-3D) / Cloud dan Layanan Digital UMKM

## Isi Repositori

- `simulasi_page.py` — simulasi algoritma *page replacement* FIFO, LRU, dan Optimal serta pengujian *Belady's anomaly*.
- `app_umkm.py` — layanan katalog UMKM sederhana dengan endpoint uji beban memori `/alokasi?mb=56` untuk observasi container Docker (cgroup v2).
- `bukti/` — tangkapan layar terminal (`ss_*.png`) dan log keluaran (`step*.txt`).

## Cara Menjalankan Simulasi

```bash
python3 simulasi_page.py --verify
python3 simulasi_page.py --mode nim --frames 4
python3 simulasi_page.py --mode nim --frames 5
python3 simulasi_page.py --mode belady
```

## Ringkasan Hasil

- **String NIM (`2 5 0 6 6 0 1 2 1 0 3 6`):**
  - 4 frame: FIFO 7 fault, LRU 8 fault, Optimal 6 fault.
  - 5 frame: FIFO 6 fault, LRU 6 fault, Optimal 6 fault.
- **Uji Belady's anomaly:**
  - String NIM (2→6 frame): FIFO turun monoton (`9, 9, 7, 6, 6`), anomali tidak muncul.
  - String klasik `1 2 3 4 1 2 5 1 2 3 4 5` (3→4 frame): FIFO naik `9 → 10` (+1 fault).
  - Uji tambahan 4→5 frame (`1 2 3 4 5 1 2 3 6 1 2 3 4 5 6`): FIFO naik `11 → 12` (+1 fault).
- **Observasi container `umkm-katalog` (batas 64 MiB RAM + 64 MiB swap):**
  - Kondisi idle: `11,93 MiB / 64 MiB`, `file=1,05 MiB`, `swap=0`, `pgfault=38.627`, `pgmajfault=0`.
  - Setelah `/alokasi?mb=56`: `63,84 MiB / 64 MiB`, `file=0`, `swap=7,40 MiB`, `pgfault=54.102`, `pgmajfault=194`.
