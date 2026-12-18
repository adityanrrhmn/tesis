# PETA.md — Peta Navigasi untuk Claude (hemat konteks)

> Baca file ini SEBELUM menjelajah folder. Kalau jawabannya ada di sini, jangan Glob/scan lagi.
> Pengguna = kurator; Claude = pengerja naskah. Perbarui peta ini setiap menambah/memindah file penting.

## Butuh apa → buka apa

| Butuh | Lokasi persis |
|---|---|
| **Naskah jadi untuk dibaca Aditya (ANTI-PDF!)** | `00 - Naskah Final (DOCX)/Proposal.docx` & `Tesis.docx` — HANYA 2 file ini, format DOCX (Aditya anti-PDF). Regenerasi via Pandoc setiap kali sumber .tex berubah. Aditya mereview di sini; Claude mengedit sumbernya di `01 - Naskah/...` |
| Menulis/merevisi BAB **tesis** | `01 - Naskah/Tesis (LaTeX MKA)/Contents/BAB_1.tex` … `BAB_7.tex` |
| Menulis/merevisi BAB **proposal** | `01 - Naskah/Proposal (LaTeX MKA)/Contents/BAB_1.tex` … `BAB_5.tex` (BAB_6/7 di folder ini = sisa template, TIDAK dipakai) |
| Abstrak | `Contents/Abstrak_ID.tex` & `Contents/Abstract_EN.tex` (per proyek naskah) |
| Menambah sitasi naskah | **`referensi.bib` DI DALAM folder proyek naskah ybs** — Proposal & Tesis punya bib masing-masing |
| Bib lapisan riset (Zotero/catatan) | `02 - Literatur/references.bib` — BUKAN yang dikompilasi LaTeX; jangan tertukar |
| Definisi istilah/akronim (`\gls`) | `GLOSARIUM.tex` per proyek naskah |
| Identitas (judul, NIM, pembimbing, penguji) | `CONFIG_TESIS.tex` per proyek naskah |
| Main file kompilasi | `LAPORAN_TESIS.tex` per proyek naskah (pdfLaTeX + BibTeX, natbib) |
| Gambar naskah | `Figures/` per proyek naskah (PDF vektor; sumber skrip di `03 - Eksperimen/src/figures/`) |
| Aturan format UGM (margin, penomoran, dll) | `99 - Template/Template Resmi UGM MIPA/Acuan Format UGM MIPA.md` |
| Cara kompilasi | `01 - Naskah/CARA KOMPILASI LaTeX (MKA).md` + skill `kompilasi-naskah` |
| Contoh format LaTeX (tabel, persamaan, algoritma, kode, gambar) | `Contents/_CONTOH_FORMAT.tex` per proyek naskah — TIDAK di-\input |
| Status per bab (apa yang belum selesai) | `01 - Naskah/Peta Naskah & Status.md` |
| Progress & timeline keseluruhan | `00 - Dashboard/Progress dan Timeline.md` · `00 - Dashboard/Dashboard Tesis.md` |
| Daftar paper + tautan unduh PDF | `02 - Literatur/Daftar Referensi & PDF.md` |
| Peta topik literatur (MOC) | `02 - Literatur/Peta Literatur (MOC).md` |
| Catatan baca per paper (1 paper = 1 file) | `02 - Literatur/Catatan Baca/` — template: `99 - Template/Template - Catatan Baca.md` |
| PDF paper (gitignored) | `02 - Literatur/PDF/` — MCP arxiv menyimpan ke sini |
| Kode / notebook / hasil eksperimen | `03 - Eksperimen/src` · `notebooks` · `results` (`data/`, `models/`, `logs/` gitignored) |
| Catatan konsep (Zettelkasten) | `04 - Catatan Atomik/` |
| **Spesifikasi topik (notasi, 4 agen, kebaruan, kontrak JSON, B1–B4)** | `04 - Catatan Atomik/Handoff Spesifikasi Tesis (2026-12).md` |
| Notula bimbingan | `05 - Bimbingan/` — template: `99 - Template/Template - Bimbingan.md` |
| Konfigurasi MCP | `.mcp.json` (kunci, gitignored) · `.mcp.json.example` (template) · `SETUP MCP.md` (panduan) |
| Agen & skill Claude | `.claude/agents/` (6 agen) · `.claude/skills/` (3 skill) — ringkasan di CLAUDE.md |

## Fakta yang sering dibutuhkan (jangan cari ulang)

- **Topik (sejak 18 Desember 2026):** Arsitektur *Multi-Agent Constraint-Aware* Berbasis *Ensemble* Prediktif Heterogen dan *Contextual Bandit* untuk Orkestrasi Kampanye Donasi Otonom. Arsitektur **non-LLM**: Agen 1 peramal (LightGBM + Prophet/SARIMAX, bobot dinamis, σ), Agen 2 penaksir konversi (CatBoost + XGBoost terkalibrasi), Agen 3 LinUCB, Agen 4 pengawas kendala primal-dual (kapasitas CS, antrean verifikasi, anti-jenuh). n8n = pengatur alur kerja saja. Topik lama (SLM/LoRA/RAG) hanya di riwayat git. Penulis: Aditya Nurrohman, S2 MKA DIKE FMIPA UGM.
- **Spesifikasi & notasi resmi:** `04 - Catatan Atomik/Handoff Spesifikasi Tesis (2026-12).md` — notasi matematis, 4 agen, klaim kebaruan, kontrak JSON, konfigurasi B1–B4 HARUS konsisten dengan dokumen ini. Tambahan di luar handoff (disetujui 18 Des 2026): **B3b** = ensemble dinamis + LinUCB tanpa Agen 4.
- **Proposal = 5 bab** — status: draf pertama BAB I–V + intisari (18 Des 2026); belum dikompilasi, belum dibimbingkan; banyak `% TODO` data/keputusan.
- **Tesis = 7 bab** — status: kerangka kosong (judul & glosarium sudah diisi); BAB I–IV diturunkan dari proposal setelah disetujui.
- **Sitasi:** natbib `\citep`/`\citet`; PDF memakai `apalike` bawaan template dan belum diklaim memenuhi APA-7 penuh. Word review memakai CSL APA-7 (`01 - Naskah/tools/apa.csl`). Kunci HARUS sudah ada di `referensi.bib` proyek ybs ; verifikasi eksistensi paper sebelum menambah entri.
- **Toolchain lokal (macOS):** Pandoc & Zotero terpasang; MacTeX belum (perlu `brew install --cask mactex-no-gui` dengan password admin).
- **Objek per bab:** Tabel (1.1), Gambar (1.1), Persamaan (1.1); algoritma `algorithm`+`algorithmic`; kode `lstlisting`.

## Anti-pola (pemborosan konteks — hindari)

- Jangan membaca `LAPORAN_TESIS.tex` / `ugmtesis.cls` penuh — Grep/baca hanya bagian yang relevan.
- `referensi.bib` bisa panjang → Grep kunci spesifik, jangan baca penuh.
- Jangan scan `.obsidian/`, `02 - Literatur/PDF/`, atau `07 - Arsip/` tanpa alasan spesifik.
- Struktur folder sudah terpetakan di sini — tidak perlu `Get-ChildItem -Recurse` dari root.
