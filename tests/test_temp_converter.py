"""Unit test untuk temp_converter."""

import contextlib
import io
import unittest

from temp_converter import (
    convert,
    from_kelvin,
    main,
    normalize_unit,
    parse_value,
    to_kelvin,
)


class TestNormalConversions(unittest.TestCase):
    def test_celsius_ke_fahrenheit(self):
        self.assertAlmostEqual(convert(100, "C", "F"), 212.0, places=6)
        self.assertAlmostEqual(convert(0, "C", "F"), 32.0, places=6)
        self.assertAlmostEqual(convert(25, "C", "F"), 77.0, places=6)
        self.assertAlmostEqual(convert(37, "C", "F"), 98.6, places=6)

    def test_fahrenheit_ke_celsius(self):
        self.assertAlmostEqual(convert(68, "F", "C"), 20.0, places=6)
        self.assertAlmostEqual(convert(98.6, "F", "C"), 37.0, places=6)
        self.assertAlmostEqual(convert(-40, "F", "C"), -40.0, places=6)

    def test_celsius_ke_kelvin(self):
        self.assertAlmostEqual(convert(0, "C", "K"), 273.15, places=6)
        self.assertAlmostEqual(convert(100, "C", "K"), 373.15, places=6)

    def test_kelvin_ke_celsius(self):
        self.assertAlmostEqual(convert(300, "K", "C"), 26.85, places=6)
        self.assertAlmostEqual(convert(273.15, "K", "C"), 0.0, places=6)

    def test_celsius_ke_reaumur(self):
        self.assertAlmostEqual(convert(100, "C", "R"), 80.0, places=6)
        self.assertAlmostEqual(convert(25, "C", "R"), 20.0, places=6)

    def test_reaumur_ke_celsius(self):
        self.assertAlmostEqual(convert(80, "R", "C"), 100.0, places=6)
        self.assertAlmostEqual(convert(-40, "R", "C"), -50.0, places=6)

    def test_fahrenheit_ke_kelvin(self):
        self.assertAlmostEqual(convert(32, "F", "K"), 273.15, places=6)
        self.assertAlmostEqual(convert(212, "F", "K"), 373.15, places=6)

    def test_kelvin_ke_fahrenheit(self):
        self.assertAlmostEqual(convert(373.15, "K", "F"), 212.0, places=6)

    def test_fahrenheit_ke_reaumur(self):
        self.assertAlmostEqual(convert(212, "F", "R"), 80.0, places=6)

    def test_reaumur_ke_fahrenheit(self):
        self.assertAlmostEqual(convert(80, "R", "F"), 212.0, places=6)

    def test_kelvin_ke_reaumur(self):
        self.assertAlmostEqual(convert(373.15, "K", "R"), 80.0, places=6)

    def test_reaumur_ke_kelvin(self):
        self.assertAlmostEqual(convert(80, "R", "K"), 373.15, places=6)

    def test_satuan_sama_tidak_berubah(self):
        for unit in ("C", "F", "K", "R"):
            self.assertAlmostEqual(convert(42.5, unit, unit), 42.5, places=6)

    def test_round_trip_semua_pasangan(self):
        units = ("C", "F", "K", "R")
        for src in units:
            for dst in units:
                with self.subTest(src=src, dst=dst):
                    kembali = convert(convert(123.45, src, dst), dst, src)
                    self.assertAlmostEqual(kembali, 123.45, places=6)


class TestTitikBekuDanDidihAir(unittest.TestCase):
    # Air membeku: 0 C = 32 F = 273.15 K = 0 R
    def test_titik_beku_air(self):
        self.assertAlmostEqual(convert(0, "C", "F"), 32.0, places=6)
        self.assertAlmostEqual(convert(0, "C", "K"), 273.15, places=6)
        self.assertAlmostEqual(convert(0, "C", "R"), 0.0, places=6)
        self.assertAlmostEqual(convert(32, "F", "C"), 0.0, places=6)
        self.assertAlmostEqual(convert(273.15, "K", "C"), 0.0, places=6)

    # Air mendidih: 100 C = 212 F = 373.15 K = 80 R
    def test_titik_didih_air(self):
        self.assertAlmostEqual(convert(100, "C", "F"), 212.0, places=6)
        self.assertAlmostEqual(convert(100, "C", "K"), 373.15, places=6)
        self.assertAlmostEqual(convert(100, "C", "R"), 80.0, places=6)
        self.assertAlmostEqual(convert(212, "F", "C"), 100.0, places=6)
        self.assertAlmostEqual(convert(373.15, "K", "C"), 100.0, places=6)
        self.assertAlmostEqual(convert(80, "R", "C"), 100.0, places=6)


class TestNolMutlak(unittest.TestCase):
    def test_nol_mutlak_valid_di_semua_skala(self):
        self.assertAlmostEqual(convert(0, "K", "C"), -273.15, places=6)
        self.assertAlmostEqual(convert(0, "K", "F"), -459.67, places=6)
        self.assertAlmostEqual(convert(0, "K", "R"), -218.52, places=6)
        self.assertAlmostEqual(convert(-273.15, "C", "K"), 0.0, places=6)
        self.assertAlmostEqual(convert(-459.67, "F", "K"), 0.0, places=6)
        self.assertAlmostEqual(convert(-218.52, "R", "K"), 0.0, places=6)

    def test_nol_mutlak_tidak_menghasilkan_negatif_nol(self):
        self.assertEqual(str(convert(-273.15, "C", "K")), "0.0")
        self.assertEqual(str(convert(-218.52, "R", "K")), "0.0")
        self.assertEqual(str(convert(-459.67, "F", "K")), "0.0")

    def test_di_bawah_nol_mutlak_ditolak(self):
        kasus = [
            (-274, "C"),
            (-273.16, "C"),
            (-460, "F"),
            (-459.68, "F"),
            (-1, "K"),
            (-0.01, "K"),
            (-219, "R"),
            (-218.53, "R"),
        ]
        for value, unit in kasus:
            with self.subTest(value=value, unit=unit):
                with self.assertRaises(ValueError) as ctx:
                    convert(value, unit, "K")
                self.assertIn("nol mutlak", str(ctx.exception))

    def test_di_bawah_nol_mutlak_ditolak_untuk_semua_tujuan(self):
        for dst in ("C", "F", "K", "R"):
            with self.subTest(dst=dst), self.assertRaises(ValueError):
                convert(-300, "C", dst)


class TestValidasiInput(unittest.TestCase):
    def test_parse_value_menerima_angka(self):
        self.assertEqual(parse_value("100"), 100.0)
        self.assertEqual(parse_value(" -40.5 "), -40.5)
        self.assertEqual(parse_value("1e2"), 100.0)

    def test_parse_value_menolak_bukan_angka(self):
        for raw in ("abc", "", "  ", "12,5", "100C", None):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                parse_value(raw)

    def test_parse_value_menolak_nan_dan_inf(self):
        for raw in ("nan", "NaN", "inf", "-inf", "Infinity"):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                parse_value(raw)

    def test_convert_menolak_nan_dan_inf(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                convert(value, "C", "F")

    def test_normalize_unit(self):
        self.assertEqual(normalize_unit("c"), "C")
        self.assertEqual(normalize_unit("Fahrenheit"), "F")
        self.assertEqual(normalize_unit(" kelvin "), "K")
        self.assertEqual(normalize_unit("réaumur"), "R")
        self.assertEqual(normalize_unit("Reaumur"), "R")

    def test_normalize_unit_tidak_dikenal(self):
        for unit in ("X", "", "Celcius", "kelvins"):
            with self.subTest(unit=unit), self.assertRaises(ValueError):
                normalize_unit(unit)

    def test_convert_satuan_tidak_dikenal(self):
        with self.assertRaises(ValueError):
            convert(10, "C", "X")
        with self.assertRaises(ValueError):
            convert(10, "X", "C")

    def test_to_dan_from_kelvin(self):
        self.assertAlmostEqual(to_kelvin(0, "C"), 273.15, places=6)
        self.assertAlmostEqual(from_kelvin(273.15, "C"), 0.0, places=6)


class TestCli(unittest.TestCase):
    def run_cli(self, argv):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = main(argv)
        return code, stdout.getvalue(), stderr.getvalue()

    def test_konversi_sukses(self):
        code, out, err = self.run_cli(["100", "C", "F"])
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), "100 C = 212.00 F")
        self.assertEqual(err, "")

    def test_konversi_nol_mutlak_sukses(self):
        code, out, _ = self.run_cli(["0", "K", "C"])
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), "0 K = -273.15 C")

    def test_satuan_huruf_kecil(self):
        code, out, _ = self.run_cli(["37", "c", "f"])
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), "37 C = 98.60 F")

    def test_help(self):
        code, out, err = self.run_cli(["--help"])
        self.assertEqual(code, 0)
        self.assertIn("Penggunaan:", out)
        self.assertEqual(err, "")

    def test_tanpa_argumen(self):
        code, _, err = self.run_cli([])
        self.assertEqual(code, 2)
        self.assertIn("Penggunaan:", err)

    def test_jumlah_argumen_salah(self):
        code, _, err = self.run_cli(["100", "C"])
        self.assertEqual(code, 2)
        self.assertIn("jumlah argumen", err)

    def test_input_bukan_angka(self):
        code, out, err = self.run_cli(["abc", "C", "F"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("bukan angka yang valid", err)

    def test_input_di_bawah_nol_mutlak(self):
        code, out, err = self.run_cli(["-300", "C", "K"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("nol mutlak", err)

    def test_satuan_tidak_dikenal(self):
        code, _, err = self.run_cli(["10", "C", "X"])
        self.assertEqual(code, 1)
        self.assertIn("tidak dikenali", err)


if __name__ == "__main__":
    unittest.main()
