"""Konversi suhu antar skala Celsius, Fahrenheit, Kelvin, dan Réaumur.

Hanya menggunakan pustaka standar Python 3 (tanpa dependency eksternal).
"""

from __future__ import annotations

import math
import sys

ABSOLUTE_ZERO_K = 0.0
_EPSILON = 1e-9

UNIT_ALIASES = {
    "C": "C",
    "CELSIUS": "C",
    "F": "F",
    "FAHRENHEIT": "F",
    "K": "K",
    "KELVIN": "K",
    "R": "R",
    "REAUMUR": "R",
    "RÉAUMUR": "R",
}

UNIT_NAMES = {
    "C": "Celsius",
    "F": "Fahrenheit",
    "K": "Kelvin",
    "R": "Réaumur",
}

USAGE = """Penggunaan:
  python3 temp_converter.py <nilai> <satuan_asal> <satuan_tujuan>

Satuan:
  C = Celsius, F = Fahrenheit, K = Kelvin, R = Réaumur
  (tidak peka huruf besar/kecil; nama lengkap juga diterima)

Contoh:
  python3 temp_converter.py 100 C F
  python3 temp_converter.py 0 K C
  python3 temp_converter.py 37 c f
"""


def normalize_unit(unit: str) -> str:
    """Kembalikan kode satuan standar (C, F, K, R) atau raise ValueError."""
    key = str(unit).strip().upper()
    if key not in UNIT_ALIASES:
        raise ValueError(
            f"Satuan '{unit}' tidak dikenali. Gunakan salah satu: C, F, K, R."
        )
    return UNIT_ALIASES[key]


def parse_value(raw: str) -> float:
    """Parse teks menjadi float hingga (finite) atau raise ValueError."""
    try:
        value = float(str(raw).strip())
    except (TypeError, ValueError):
        raise ValueError(f"Nilai '{raw}' bukan angka yang valid.") from None
    if not math.isfinite(value):
        raise ValueError(
            f"Nilai '{raw}' bukan angka yang valid (harus hingga, bukan NaN/tak hingga)."
        )
    return value


def to_kelvin(value: float, unit: str) -> float:
    """Konversi nilai dari satuan tertentu ke Kelvin (tanpa validasi nol mutlak)."""
    code = normalize_unit(unit)
    if code == "C":
        return value + 273.15
    if code == "F":
        return (value + 459.67) * 5.0 / 9.0
    if code == "K":
        return value
    # Réaumur: 1 R = 1.25 K, 0 R = 273.15 K
    return value * 1.25 + 273.15


def from_kelvin(kelvin: float, unit: str) -> float:
    """Konversi nilai Kelvin ke satuan tujuan."""
    code = normalize_unit(unit)
    if code == "C":
        return kelvin - 273.15
    if code == "F":
        return kelvin * 9.0 / 5.0 - 459.67
    if code == "K":
        return kelvin
    # Réaumur: 1 K = 0.8 R
    return (kelvin - 273.15) * 0.8


def convert(value: float, from_unit: str, to_unit: str) -> float:
    """Konversi suhu antar skala dengan validasi batas nol mutlak.

    Raises:
        ValueError: satuan tidak dikenali atau nilai di bawah nol mutlak.
    """
    src = normalize_unit(from_unit)
    dst = normalize_unit(to_unit)
    if not math.isfinite(value):
        raise ValueError("Nilai suhu harus berupa angka hingga (bukan NaN/tak hingga).")

    kelvin = to_kelvin(value, src)
    if kelvin < ABSOLUTE_ZERO_K - _EPSILON:
        raise ValueError(
            f"Suhu {value:g} {src} berada di bawah nol mutlak "
            f"(0 K / -273.15 C / -459.67 F / -218.52 R)."
        )
    if abs(kelvin) <= _EPSILON:
        kelvin = 0.0  # hindari -0.0 dan noise floating-point di sekitar nol mutlak
    return from_kelvin(kelvin, dst)


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        print(USAGE, file=sys.stderr)
        return 2
    if args[0] in ("-h", "--help"):
        print(USAGE)
        return 0
    if len(args) != 3:
        print(
            "Error: jumlah argumen tidak sesuai (butuh: <nilai> <satuan_asal> <satuan_tujuan>).",
            file=sys.stderr,
        )
        print(USAGE, file=sys.stderr)
        return 2

    raw_value, from_unit, to_unit = args
    try:
        value = parse_value(raw_value)
        src = normalize_unit(from_unit)
        dst = normalize_unit(to_unit)
        result = convert(value, src, dst)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"{value:g} {src} = {result:.2f} {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
