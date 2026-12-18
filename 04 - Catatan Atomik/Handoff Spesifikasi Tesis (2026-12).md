---
tags: [spesifikasi, handoff, metodologi]
jenis: spesifikasi
tanggal: 2026-12-18
---
# DOKUMEN HANDOFF SPESIFIKASI TEKNIS & METODOLOGI TESIS S2

> Sumber kebenaran notasi, pembagian agen, dan klaim kebaruan untuk topik baru (diserahkan penulis 18 Desember 2026). Naskah `.tex` harus konsisten dengan dokumen ini.

## 0. Instruksi Sistem untuk AI Lanjutan
* **Pematuhan Outline:** Gunakan susunan *outline*, penomoran bab, dan pedoman format proposal kampus yang sudah kamu ketahui. Petakan seluruh materi di bawah ini ke dalam struktur tersebut tanpa mengubah format resmi kampus.
* **Aturan Konsistensi:** Pertahankan seluruh notasi matematis, pembagian 4 agen, dan klaim *novelty* secara konsisten. Jangan mengubah sistem menjadi berbasis LLM; arsitektur ini adalah **Non-LLM Multi-Agent System (MAS)**.
* **Posisi n8n:** Perlakukan **n8n** murni sebagai *workflow orchestrator* (lapisan eksekusi dan integrasi CRM), bukan sebagai kebaruan ilmiah (*novelty*).
* **Aturan Sitasi:** Jangan mengarang referensi fiktif. Tandai kebutuhan sitasi pustaka dengan `[PERLU VERIFIKASI REFERENSI: topik/kata kunci]` agar penulis dapat memverifikasi judul paper, penulis, tahun, dan DOI asli.

---

## 1. Identitas Riset & Klaim Novelty
* **Judul Tesis:** *Arsitektur Multi-Agent Constraint-Aware Berbasis Ensemble Prediktif Heterogen dan Contextual Bandit untuk Orkestrasi Kampanye Donasi Otonom*
* **Domain & Data:** Platform filantropi digital (*corong/funnel* donasi), mencakup data historis *Order masuk*, transaksi *Selesai*, *Checkout Tertinggal*, *Follow-up* Customer Service (CS), antrean *Perlu Verifikasi* (AI vs Manusia), program donasi (*Produk*), *Event CRM*, dan pola jam sibuk (puncak pagi sekitar 05.00–08.00 WIB).
* **Klaim Novelty (Kebaruan Ilmiah):**
  1. **Dynamic Heterogeneous Ensemble:** Penggabungan model lintas keluarga (deret waktu + *gradient boosting*) dengan bobot dinamis berbasis galat terbaru serta kuantifikasi ketidakpastian ($\sigma_t$).
  2. **Uncertainty- & Constraint-Aware Contextual Bandit:** Integrasi *LinUCB* dengan penalti ketidakpastian dan mekanisme *primal-dual* ($\mu_{l,t}$) yang dijalankan oleh agen pengawas kendala operasional (*Constraint Critic*).
  3. **Non-LLM Multi-Agent Coordination:** Koordinasi 4 agen otonom berbasis pertukaran vektor numerik dan kontrak JSON deterministik tanpa halusinasi angka, terhubung ke *closed-loop feedback* harian.

---

## 2. Bahan Inti untuk Dipetakan ke Outline Proposal
* **Fokus Masalah:**
  1. Fluktuasi kas harian ekstrem dan celah konversi lebar antara *order masuk* dan *selesai* (*checkout* tertinggal).
  2. Model *forecasting* tunggal rentan gagal saat terjadi perubahan rezim data (*concept drift* pada hari khusus/kampanye), sedangkan pendekatan LLM murni berisiko halusinasi numerik, boros biaya, dan latensi tinggi.
  3. Keputusan kampanye yang hanya mengejar proyeksi donasi tertinggi berisiko melampaui kapasitas CS, menumpuk antrean verifikasi manual, dan memicu kejenuhan pesan (*donor fatigue*).
* **Pertanyaan Penelitian:**
  1. Bagaimana merancang arsitektur *multi-agent* non-LLM yang mengintegrasikan *ensemble* prediktif heterogen dengan *contextual bandit* untuk rekomendasi aksi kampanye donasi?
  2. Bagaimana mekanisme *constraint-aware* (*primal-dual*) mengendalikan pelanggaran kapasitas CS, antrean verifikasi, dan *donor fatigue* tanpa mengorbankan performa kas?
  3. Seberapa besar peningkatan proyeksi kas bersih, penurunan *cumulative regret*, dan penurunan *constraint violation rate* (CVR) dibandingkan *baseline*?
* **Batasan Penelitian:** Data donatur dianonimisasi (ID terenkripsi); evaluasi utama menggunakan simulasi *offline* berbasis data historis berurutan waktu (*temporal split*); tidak mencakup pembuatan konten kreatif/teks kampanye.
* **Kata Kunci Tinjauan Pustaka:** *Constrained Contextual Bandits*, *Primal-Dual Bandits* (*Bandits with Knapsacks*, *Safe LinUCB*), *Heterogeneous Ensemble Forecasting* & *Dynamic Model Weighting* (LightGBM, CatBoost, XGBoost, Prophet/SARIMAX), *Multi-Agent Systems (MAS) for Resource Allocation*, dan *Uplift Modeling / Conversion Prediction* pada *abandoned checkout recovery*.
* **Tahapan Metodologi:** (1) Akuisisi & Anonimisasi Data CRM, (2) Rekayasa Fitur Temporal & Perilaku, (3) Pelatihan & Kalibrasi Ensemble Heterogen (Agent 1 & 2), (4) Desain Policy LinUCB & Primal-Dual Critic (Agent 3 & 4), (5) Integrasi Orkestrasi n8n ↔ FastAPI, (6) Evaluasi *Offline* & *Ablation Study*.

---

## 3. Spesifikasi Arsitektur & Formulasi Matematis

### Pembagian 4 Agen Otonom
1. **Agent 1 (Demand & Timing Forecaster):** Ensemble $M_1$ (LightGBM + Prophet/SARIMAX) → memprediksi proyeksi kas/order $\hat{y}_t(a)$ dan ketidakpastian $\sigma_t(a)$.
2. **Agent 2 (Conversion & Recovery Estimator):** Ensemble $M_2$ (CatBoost + XGBoost terkalibrasi) → memprediksi probabilitas pemulihan *checkout* tertinggal $\hat{q}_t(a)$.
3. **Agent 3 (Action Policy & Campaign Optimizer):** Menjalankan **LinUCB** pada vektor konteks $x_{t,a}$ untuk memilih aksi $a = (p, g, w, b)$ (program $p$, segmen $g$, jendela waktu $w$, ukuran *batch* $b$).
4. **Agent 4 (Constraint Critic & Arbiter):** Mengevaluasi $L=3$ kendala operasional (kapasitas CS, antrean verifikasi, *anti-fatigue*) dan memperbarui pengali penalti $\mu_{l,t}$.

### Persamaan Inti
* **Bobot Dinamis Ensemble ($k \in \{1,2\}$):**
$$\alpha_{m,t} = \frac{\exp(-e_{m,t-1} / \tau)}{\sum_{j \in M_k} \exp(-e_{j,t-1} / \tau)}$$

* **Prediksi & Ketidakpastian:**
$$\hat{y}_t(a) = \sum_{m \in M_1} \alpha_{m,t} \hat{y}_{m,t}(s_t, a), \quad \hat{q}_t(a) = \sum_{m \in M_2} \alpha_{m,t} \hat{q}_{m,t}(s_t, a)$$
$$\sigma_t(a) = \sqrt{\sum_{m \in M_1} \alpha_{m,t} \left(\hat{y}_{m,t}(s_t, a) - \hat{y}_t(a)\right)^2}$$

* **LinUCB (Agent 3):**
$$x_{t,a} = \phi\big(s_t, a, \hat{y}_t(a), \hat{q}_t(a), \sigma_t(a)\big) \in \mathbb{R}^d, \quad \hat{\theta}_t = A_t^{-1} v_t$$
$$\text{UCB}_t(a) = x_{t,a}^\top \hat{\theta}_t + \beta \sqrt{x_{t,a}^\top A_t^{-1} x_{t,a}}$$

* **Keputusan Terkoordinasi Constraint-Aware (Agent 3 + Agent 4):**
$$a_t^* = \arg\max_{a \in \mathcal{A}_t} \left[ \text{UCB}_t(a) - \gamma \sigma_t(a) - \sum_{l=1}^{L} \mu_{l,t} \max\!\big(0, g_l(s_t, a)\big) \right]$$
dengan kendala $g_l(s_t, a) \le 0$ untuk kapasitas CS ($g_1$), antrean verifikasi ($g_2$), dan *anti-fatigue* ($g_3$).

* **Pembaruan Primal-Dual & Closed-Loop:**
$$\mu_{l,t+1} = \max\!\big(0, \mu_{l,t} + \eta\, g_l(s_t, a_t^*)\big)$$
$$r_t = R_t^{\text{kas}} - \kappa\, O_t^{\text{beban}}, \quad A_{t+1} = A_t + x_{t,a_t^*} x_{t,a_t^*}^\top, \quad v_{t+1} = v_t + r_t x_{t,a_t^*}$$

---

## 4. Pseudocode Siklus Koordinasi (Python/FastAPI)
```text
INISIALISASI:
  A_0 = lambda * I_d, v_0 = 0, mu_l = 0 untuk l = 1..L
  Bobot awal alpha_{m,0} = 1 / |M_k|

UNTUK setiap siklus t = 1..T (dipicu oleh n8n):
  1. Terima state s_t dan daftar kandidat aksi A_t dari n8n
  2. Hitung bobot dinamis alpha_{m,t} dari galat historis e_{m,t-1}
  3. UNTUK setiap kandidat aksi a di A_t:
       - Agent 1: hitung y_hat(a) dan sigma_t(a)
       - Agent 2: hitung q_hat(a)
       - Susun vektor konteks x_{t,a} (lakukan normalisasi fitur)
       - Agent 3: hitung skor UCB_t(a)
       - Agent 4: hitung pelanggaran kendala g_l(s_t, a) untuk l = 1..L
       - Hitung skor akhir: Score(a) = UCB_t(a) - gamma*sigma_t(a) - sum(mu_{l,t} * max(0, g_l))
  4. Pilih a_t* = argmax Score(a)
  5. Kirim JSON a_t* ke n8n untuk eksekusi / persetujuan tim CS

SAAT umpan balik aktual periode t masuk dari CRM (endpoint /feedback):
  6. Hitung reward bersih r_t = R_kas - kappa * O_beban (dinormalisasi)
  7. Perbarui A_{t+1}, v_{t+1}, mu_{l,t+1}, dan galat model e_{m,t}
```

---

## 5. Kontrak Integrasi n8n ↔ FastAPI (JSON)

### Request dari n8n ke FastAPI (`POST /api/v1/decide`)
```json
{
  "cycle_id": "2026-12-19_0500",
  "state": {
    "hour_wib": 5,
    "day_of_week": 6,
    "is_special_day": false,
    "pending_checkout_count": 420,
    "cs_available_capacity": 150,
    "manual_verification_queue": 24
  },
  "candidate_actions": [
    {
      "action_id": "act_01",
      "program_id": "prog_wakaf_air",
      "donor_segment": "abandoned_checkout_24h",
      "send_window_wib": "05:30-06:30",
      "batch_size": 120
    }
  ]
}
```

### Response dari FastAPI ke n8n
```json
{
  "cycle_id": "2026-12-19_0500",
  "selected_action": {
    "action_id": "act_01",
    "action_type": "trigger_followup_batch",
    "program_id": "prog_wakaf_air",
    "donor_segment": "abandoned_checkout_24h",
    "send_window_wib": "05:30-06:30",
    "max_batch_size": 120
  },
  "predictions": {
    "expected_cash_p50": 45200000,
    "uncertainty_sigma": 3100000,
    "conversion_prob": 0.28
  },
  "constraint_status": {
    "cs_capacity_ok": true,
    "verification_queue_ok": true,
    "anti_fatigue_ok": true,
    "penalty_applied": 0.0
  }
}
```

*Catatan Alur n8n:* `Cron Trigger` → `Query CRM` → `HTTP Request (/decide)` → `IF constraint_status OK` → `Eksekusi Antrean CRM / Notifikasi Approval CS` → (H+1) `Query Hasil Aktual` → `HTTP Request (/feedback)`.

---

## 6. Protokol Eksperimen & Ablation Study
* **Pemisahan Data:** Wajib menggunakan *expanding/rolling temporal split* (bukan *random split*) untuk mencegah *temporal leakage*.
* **Evaluator Terpisah (Anti-Circular Evaluation):** Latih satu model *oracle* terpisah pada data historis uji untuk mensimulasikan respons konversi/kas terhadap aksi yang dipilih agen.
* **Konfigurasi Baseline & Ablation:**
  1. `B1`: Heuristik statis (jadwal kirim tetap tanpa ML/Bandit).
  2. `B2`: Single ML Model (LightGBM saja) + aturan ambang batas statis.
  3. `B3`: Ensemble Heterogen Statis + LinUCB **tanpa** Agent 4 (*unconstrained*).
  > Tambahan 18 Desember 2026 (disetujui penulis): `B3b` = Ensemble Heterogen Dinamis + LinUCB **tanpa** Agent 4, agar B3→B3b→B4→Proposed masing-masing hanya mengubah satu faktor.
  4. `B4`: Ensemble Heterogen Dinamis + LinUCB + Agent 4 **tanpa** penalti ketidakpastian ($\gamma = 0$).
  5. `Proposed`: Arsitektur penuh (*Dynamic Ensemble* + *Uncertainty-Aware LinUCB* + *Primal-Dual Constraint Critic*).
