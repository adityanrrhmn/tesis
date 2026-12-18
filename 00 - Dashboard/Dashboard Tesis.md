---
tags: [dashboard]
jenis: dashboard
---
# 🎓 Dashboard Tesis

> [!info] Identitas
> - **Nama / NIM:** Aditya Nurrohman / 25/574386/PPA/07244
> - **Judul:** Arsitektur *Multi-Agent Constraint-Aware* Berbasis *Ensemble* Prediktif Heterogen dan *Contextual Bandit* untuk Orkestrasi Kampanye Donasi Otonom
> - **Prodi:** S2 Magister Kecerdasan Artifisial — DIKE, FMIPA UGM
> - **Pembimbing 1:** Prof. Dr. Azhari, MT.
> - **Pembimbing 2:** Dr.techn. Guntur Budi Herwanto, S.Kom., M.Cs.
> - **Tahap:** Penyusunan proposal (draf pertama, topik baru belum dibimbingkan)
> - **Target sidang:** _belum ditentukan_

## 📌 Status saat ini

> [!info] Draf pertama proposal — 18 Desember 2026
> - Topik lama dikosongkan; proposal BAB I–V ditulis ulang dari dokumen handoff ([[Handoff Spesifikasi Tesis (2026-12)]]).
> - Belum dikompilasi (MacTeX belum terpasang) dan belum ada hasil eksperimen.
> - Bagian yang butuh data/keputusan ditandai `% TODO` di `.tex`.

> [!todo] Langkah berikutnya
> - [ ] Konsultasikan topik baru dengan pembimbing.
> - [ ] Konfirmasi akses & izin data platform, rentang waktu, dan prosedur anonimisasi.
> - [ ] Lengkapi referensi bertanda `[PERLU VERIFIKASI REFERENSI]`.
> - [ ] Konfirmasi definisi kendala (kapasitas CS, batas antrean, anti-jenuh) dengan tim operasional.
> - [ ] Pasang MacTeX lalu kompilasi.

## 🗂️ Navigasi cepat

- **Naskah final (LaTeX):** [[Peta Naskah & Status]] · folder `01 - Naskah/Tesis (LaTeX MKA)` & `Proposal (LaTeX MKA)`
- **Acuan format:** [[Acuan Format UGM MIPA]] · [[CARA KOMPILASI LaTeX (MKA)]]
- **Riset:** [[Peta Literatur (MOC)]] · [[Progress dan Timeline]]
- **Setup:** [[SETUP MCP]]

## 📈 Progress bab (Tesis — 7 bab)

| Bab | Berkas | Status |
|---|---|---|
| I Pendahuluan | `BAB_1.tex` | 🔴 Belum |
| II Tinjauan Pustaka | `BAB_2.tex` | 🔴 Belum |
| III Dasar Teori | `BAB_3.tex` | 🔴 Belum |
| IV Metodologi | `BAB_4.tex` | 🔴 Belum |
| V Implementasi Sistem | `BAB_5.tex` | 🔴 Belum |
| VI Hasil & Pembahasan | `BAB_6.tex` | 🔴 Belum |
| VII Penutup | `BAB_7.tex` | 🔴 Belum |
| Intisari / Abstract | `Abstrak_ID.tex` / `Abstract_EN.tex` | 🔴 Belum |

> Legenda: 🔴 Belum · 🟡 Draf · 🟢 Selesai · ✅ Disetujui pembimbing · Detail di [[Peta Naskah & Status]]

## 📚 Literatur terbaru

```dataview
TABLE penulis AS "Penulis", tahun AS "Tahun", status AS "Status"
FROM "02 - Literatur/Catatan Baca"
SORT file.mtime DESC
LIMIT 10
```

> [!note] Catatan: blok `dataview` di atas memerlukan plugin **Dataview** (opsional). Jika belum diinstal, abaikan — tabel tidak akan tampil.

## 🧪 Eksperimen terbaru

```dataview
TABLE status, tanggal
FROM "03 - Eksperimen"
WHERE jenis = "eksperimen"
SORT tanggal DESC
LIMIT 5
```
