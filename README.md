# hermes

Kumpulan kode hasil hermes teknohole.

## Kalkulator Konversi Suhu CLI (`temp_converter.py`)

Program CLI sederhana untuk mengonversi suhu antar skala **Celsius (C)**,
**Fahrenheit (F)**, **Kelvin (K)**, dan **Réaumur (R)**.
Hanya membutuhkan **Python 3** standar — tanpa dependency eksternal.

### Cara Menjalankan

```bash
python3 temp_converter.py <nilai> <satuan_asal> <satuan_tujuan>
```

- Satuan tidak peka huruf besar/kecil (`c`/`C`) dan nama lengkap juga diterima
  (`Celsius`, `Fahrenheit`, `Kelvin`, `Reaumur`/`Réaumur`).
- Suhu di bawah nol mutlak (`0 K`, `-273.15 C`, `-459.67 F`, `-218.52 R`)
  ditolak dengan pesan error yang jelas dan exit code `1`.
- Nilai bukan angka atau `NaN`/`tak hingga` juga ditolak dengan exit code `1`.
- Jumlah argumen salah → exit code `2` beserta teks penggunaan.

### Contoh Penggunaan

```bash
$ python3 temp_converter.py 100 C F
100 C = 212.00 F

$ python3 temp_converter.py 0 C K
0 C = 273.15 K

$ python3 temp_converter.py 37 c f
37 C = 98.60 F

$ python3 temp_converter.py 0 K C
0 K = -273.15 C

$ python3 temp_converter.py -300 C K
Error: Suhu -300 C berada di bawah nol mutlak (0 K / -273.15 C / -459.67 F / -218.52 R).

$ python3 temp_converter.py abc C F
Error: Nilai 'abc' bukan angka yang valid.
```

### Menjalankan Unit Test

```bash
python3 -m unittest discover -s tests -t . -v
```

### Rumus Konversi

| Dari | Ke Kelvin |
| --- | --- |
| Celsius | `K = C + 273.15` |
| Fahrenheit | `K = (F + 459.67) × 5/9` |
| Kelvin | `K = K` |
| Réaumur | `K = R × 1.25 + 273.15` |
