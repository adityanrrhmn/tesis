---
tags: [dashboard]
jenis: dashboard
---
# 🎓 Dashboard Tesis

> [!info] Identitas
> - **Nama / NIM:** Aditya Nurrohman / 25/574386/PPA/07244
> - **Judul:** Optimasi Akurasi *Local Small Language Model* Menggunakan *Fine-Tuning* LoRA dan *Re-Ranked Retrieval-Augmented Generation* pada *AI Agent Workflow Automation*
> - **Prodi:** S2 Magister Kecerdasan Artifisial — DIKE, FMIPA UGM
> - **Pembimbing 1:** Prof. Dr. Azhari, MT.
> - **Pembimbing 2:** Dr.techn. Guntur Budi Herwanto, S.Kom., M.Cs.
> - **Tahap:** Penyusunan proposal (disetujui pembimbing untuk lanjut)
> - **Target sidang:** _belum ditentukan_

## 📌 Status saat ini

> [!info] Revisi bimbingan 9 Oktober 2026
> - Proposal BAB I-V: **51 halaman PDF**, termasuk bagian awal dan daftar pustaka.
> - Audit metadata **47 entri**; **33 dipakai** dalam naskah aktif. Audit tidak menjamin seluruh klaim di literatur benar atau telah direplikasi.
> - Kompilasi, sitasi, referensi silang, dan glosarium diperiksa. Word review diperbarui dari sumber yang sama.
> - Paket: `05 - Bimbingan/Paket Bimbingan 2026-10/` (PDF, panduan bimbingan, laporan audit).
> - Belum ada hasil eksperimen baru atau persetujuan final yang dilaporkan.

> [!todo] Keputusan dalam bimbingan
> - [ ] Pertahankan Qwen3-4B-Instruct-2507 dan helpdesk internal; konfirmasi bahasa, sumber/izin data, dan pemeriksa keberhasilan tugas.
> - [ ] Konfirmasi penelaah kedua serta kapasitas kurasi dan anotasi.
> - [ ] Konfirmasi perangkat dan pilot memori, waktu, serta ketelitian statistik untuk model utama yang telah dipilih.
> - [ ] Tentukan tenggat bootcamp/seminar dan gaya sitasi akhir.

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
