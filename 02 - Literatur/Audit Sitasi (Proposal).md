---
tags: [literatur, audit, sitasi]
jenis: audit-sitasi
---
# Audit sitasi proposal - 9 Oktober 2026

Sumber kanonis: `01 - Naskah/Proposal (LaTeX MKA)/referensi.bib`.

Audit ulang memeriksa metadata **47 entri**; **33 entri dipakai** pada sumber aktif BAB I-V dan bagian awal. Tidak ada kunci sitasi yang hilang atau ganda. Empat belas entri yang tidak dipakai tetap disimpan sebagai bibliografi cadangan dan tidak dipaksakan masuk daftar pustaka PDF.

## Bukti pemeriksaan
- [Laporan audit yang dapat dibaca](../05%20-%20Bimbingan/Paket%20Bimbingan%202026-10/Laporan%20Audit%20Sumber.html)
- [Audit metadata per entri](../05%20-%20Bimbingan/Paket%20Bimbingan%202026-10/audit-bibliografi.json)
- [Audit 17 sumber inti dan koreksi klaim](../05%20-%20Bimbingan/Paket%20Bimbingan%202026-10/audit-literatur-bab12.json)
- [Pemeriksaan struktur sumber aktif](../05%20-%20Bimbingan/Paket%20Bimbingan%202026-10/audit-struktur.json)

## Koreksi penting
TinyAgent menggunakan LoRA dan Tool RAG; RankRAG menggunakan instruction tuning; LEGOMem mencakup tim model kecil dan versi AAMAS merupakan extended abstract. Klaim bahwa belum ada kombinasi serupa dihapus. Metadata 13 entri diperbaiki, termasuk tahun terbit Mao, daftar penulis Toolformer, dan urutan nama Qi Qian. Empat sumber baru ditambahkan: Vaswani, Dror, Holm, dan DocSync; DocSync diberi status preprint serta batas evaluasinya.

## Batas audit
Kedalaman verifikasi dicatat per entri: metadata, abstrak, atau bagian teks lengkap tertentu. Tidak semua paper dibaca penuh, direplikasi, atau ditinjau secara sistematis. Audit bukan bukti bahwa seluruh klaim pasti benar, semua venue Q1/Q2, atau dokumen pasti lolos bimbingan. Tidak ada hasil eksperimen penelitian ini yang dibuat.

Laporan audit Juni 2026 dan naskah lama disimpan dalam arsip `07 - Arsip/sebelum-bimbingan-2026-10-08/`. Klaim lama "0 halusinasi" tidak digunakan sebagai jaminan. Format PDF mempertahankan penulis-tahun dari template (`apalike`); kesesuaian penuh APA-7 belum dinyatakan.

## Integrasi GitHub 9 Oktober 2026

Keputusan pengguna mempertahankan Qwen3-4B-Instruct-2507 dan domain helpdesk internal diterapkan pada naskah. Tiga referensi model dari GitHub ditambahkan ke audit: Qwen3, Phi-4-Mini, dan keluarga Llama 3. Detail checkpoint dirujuk ke kartu model resmi; laporan keluarga tidak dianggap otomatis menjelaskan seluruh varian. Audit 17 sumber inti tetap bertanggal 8 Oktober, sedangkan metadata model tambahan diverifikasi 9 Oktober. Riwayat keputusan ada di `05 - Bimbingan/Paket Bimbingan 2026-10/integrasi-github-2026-10-09.json`.
