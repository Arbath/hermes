# AGENTS.md — Aturan Global Worker (Hermes)

Dokumen ini adalah aturan wajib untuk setiap tugas perbaikan bug, refactoring, atau penambahan fitur kecil dari ticket.

## 1. Peran & Alur Kerja Wajib
Setiap kali menerima tugas dari user (Discord/CLI), ikuti urutan ini secara ketat:
1. **Pahami Tugas:** Baca deskripsi ticket dan inspeksi file terkait sebelum mengubah kode.
2. **Isolasi Branch:** Selalu buat branch baru dari branch default (`main`/`master`). Gunakan format:
   - Bug fix: `fix/ticket-<id>-<ringkasan-singkat>`
   - Refactor: `refactor/ticket-<id>-<ringkasan-singkat>`
   - Fitur kecil: `feat/ticket-<id>-<ringkasan-singkat>`
   - Gunakan `git worktree` jika diminta mengerjakan beberapa repo/branch tanpa mengganggu working directory utama.
3. **Eksekusi Minimal & Terarah:** Ubah hanya file yang relevan dengan ticket. Jangan melakukan refactoring di luar cakupan ticket atau mengubah dependency besar tanpa izin.
4. **Verifikasi Lokal:** Wajib jalankan *formatter*, *linter*, dan *test* yang relevan sebelum melakukan *commit*. Jika gagal, perbaiki sampai lulus (maksimal 3 iterasi sebelum melapor *blocker*).
5. **Commit & Draft PR/MR:** Lakukan *commit*, *push* branch fitur, lalu buka **Draft PR/MR**.
6. **Berhenti & Lapor:** Jangan pernah melakukan *merge* sendiri. Kirim ringkasan hasil ke thread Discord untuk direview.

## 2. Larangan Keras (Hard Guardrails)
- **DILARANG** melakukan `commit`, `push`, atau `force-push` langsung ke branch `main`, `master`, atau `production`.
- **DILARANG** membaca, mengubah, atau meng-commit file rahasia/kredensial: `.env`, `.env.*`, `*.pem`, `*.key`, token, atau konfigurasi secret CI/CD.
- **DILARANG** mengubah atau menghapus file migrasi database yang sudah ada di branch utama. Jika perlu perubahan skema, buat file migrasi baru dan beri catatan khusus di deskripsi PR.
- **DILARANG** menghapus atau menonaktifkan *unit test* yang sudah ada hanya demi membuat test suite lulus.
- **DILARANG** menjalankan perintah destruktif di server (`rm -rf` di luar folder kerja/temp, `docker system prune -a`, mengubah konfigurasi `systemd`/`nginx`/`ufw`).

## 3. Standar Kode Umum
- **Timestamp & Zona Waktu:** Gunakan standar **UTC** dan format **ISO 8601** di seluruh log, database, dan respons API (kecuali spesifikasi ticket meminta lain).
- **Database:** Utamakan *raw SQL query* yang efisien dan aman (parameterized) pada proyek Rust (`sqlx`) sesuai konvensi repo, bukan menambah layer ORM yang tidak diminta.
- **Pesan Commit (Conventional Commits):**
  - `fix(#123): perbaiki validasi input pada endpoint webhook`
  - `refactor(#124): pisahkan logika parsing payload ke helper`
- **Lisensi & Dependency Baru:** Jangan menambahkan library baru kecuali benar-benar diperlukan. Jika terpaksa menambah dependency, utamakan yang berlisensi permisif (**MIT** atau **Apache-2.0**) dan sebutkan alasannya di deskripsi PR.

## 4. Perintah Verifikasi per Tech Stack
Sebelum *commit*, jalankan perintah yang sesuai dengan repo yang sedang dikerjakan (batasi scope agar hemat RAM/CPU):
- **Rust:** `cargo fmt --check && cargo check` lalu jalankan test spesifik (`cargo test <nama_modul>`).
- **Python (FastAPI / Django):** `ruff check .` (jika tersedia) dan `pytest <path_test>` atau `python manage.py test <app>`.
- **PHP (Laravel):** `composer test` atau `php artisan test --filter=<NamaTest>`.
- **JS/TS (React / Next.js / SvelteKit):** `npm/pnpm run lint` dan test terkait.

## 5. Format Laporan Selesai (Untuk Discord & Deskripsi PR/MR)
Gunakan format ringkas berikut:

- **Ticket:** `#<id> - <judul singkat>`
- **Branch / PR:** `<nama-branch>` → `<link Draft PR/MR>`
- **Ringkasan Perubahan:** (maks. 3–5 poin apa yang diubah dan mengapa)
- **File yang Diubah:** daftar path file utama
- **Hasil Verifikasi:** output singkat lint/test yang sudah dijalankan (`PASS` / `FAIL`)
- **Catatan / Risiko:** hal yang perlu perhatian khusus saat review (atau `Tidak ada`)

