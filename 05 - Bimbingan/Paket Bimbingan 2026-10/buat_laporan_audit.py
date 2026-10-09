"""Render the two local audit JSON files as a standalone, printable HTML report.

Run: python buat_laporan_audit.py
No network calls, third-party packages, or changes to the source audits.
"""
from __future__ import annotations

from collections import Counter
from datetime import date
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import quote, unquote, urlparse


ROOT = Path(__file__).resolve().parent
CLAIMS = ROOT / "audit-literatur-bab12.json"
BIBLIOGRAPHY = ROOT / "audit-bibliografi.json"
OUTPUT = ROOT / "Laporan Audit Sumber.html"
VALIDATION = ROOT / "validasi-laporan-audit.json"
STATUS_LABELS = {
    "verified_metadata_enriched": "Metadata dicocokkan dan dilengkapi",
    "corrected_metadata": "Metadata dikoreksi",
    "new_verified_reference": "Referensi baru; metadata dicocokkan",
    "verified_metadata_added_from_remote_merge": "Referensi hasil merge; metadata dicocokkan pada pembaruan",
}
DEPTH_LABELS = {
    "metadata_only": "Metadata",
    "metadata_and_abstract": "Metadata dan abstrak",
    "targeted_fulltext_passages": "Bagian teks lengkap yang relevan",
    "metadata_abstract_and_selected_fulltext_passages": "Metadata, abstrak, dan bagian teks lengkap yang relevan",
    "selected_model_card_passages": "Bagian kartu model resmi yang relevan",
}
FIELD_LABELS = {
    "author": "Penulis", "title": "Judul", "year": "Tahun",
    "booktitle": "Prosiding", "journal": "Jurnal", "volume": "Volume",
    "number": "Nomor", "pages": "Halaman / nomor artikel",
    "doi": "DOI", "url": "URL", "note": "Catatan", "eprint": "eprint",
    "archivePrefix": "Arsip", "publisher": "Penerbit", "month": "Bulan",
}


def h(value: object) -> str:
    return escape(str(value) if value is not None else "—", quote=True)


def ident(prefix: str, key: str) -> str:
    return prefix + re.sub(r"[^a-zA-Z0-9_-]", "-", key)


def link(url: str, label: str | None = None) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in {"https", "http"} or not parsed.netloc:
        raise ValueError(f"URL primer tidak sah: {url!r}")
    return f'<a href="{h(url)}">{h(label or url)}</a>'


def url_list(urls: list[str]) -> str:
    return "<ul class=links>" + "".join(f"<li>{link(u)}</li>" for u in dict.fromkeys(urls)) + "</ul>" if urls else "<span class=muted>Tidak dicantumkan dalam audit.</span>"


def source_urls(source: dict) -> list[str]:
    return [v for k, v in source.items() if k.startswith("url") and isinstance(v, str)]


def table(headers: list[str], rows: list[list[str]], cls: str = "") -> str:
    return f'<table class="{h(cls)}"><thead><tr>' + "".join(f"<th scope=col>{h(v)}</th>" for v in headers) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{v}</td>" for v in row) + "</tr>" for row in rows) + "</tbody></table>"


def bullets(items: list[str]) -> str:
    return "<ul>" + "".join(f"<li>{h(item)}</li>" for item in items) + "</ul>"


def date_label(value: str) -> str:
    day = date.fromisoformat(value)
    months = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
    return f"{day.day} {months[day.month-1]} {day.year}"


def load_inputs() -> tuple[dict, dict]:
    claims = json.loads(CLAIMS.read_text(encoding="utf-8-sig"))
    bib = json.loads(BIBLIOGRAPHY.read_text(encoding="utf-8-sig"))
    assert claims.get("schema_version") == 1, "Schema audit klaim tidak dikenal"
    for key in ("tanggal_audit", "ruang_lingkup", "batas_verifikasi", "sumber", "koreksi_utama"):
        assert key in claims, f"Field klaim hilang: {key}"
    for key in ("audit_date", "scope", "method", "limits", "entries", "final_entry_count"):
        assert key in bib, f"Field bibliografi hilang: {key}"
    assert len(bib["entries"]) == bib["final_entry_count"], "Jumlah entri bibliografi tidak konsisten"
    bib_keys = [e["key"] for e in bib["entries"]]
    claim_keys = [s["key"] for s in claims["sumber"]]
    assert len(bib_keys) == len(set(bib_keys)), "Key bibliografi berulang"
    assert len(claim_keys) == len(set(claim_keys)), "Key sumber inti berulang"
    assert set(claim_keys) <= set(bib_keys), "Ada sumber inti belum berada dalam audit bibliografi"
    for entry in bib["entries"]:
        for field in ("key", "status", "metadata", "primary_source_urls", "verification_note"):
            assert field in entry, f"{entry.get('key')}: field {field} hilang"
        assert {"title", "author", "year"} <= entry["metadata"].keys(), entry["key"]
        assert entry["primary_source_urls"], f"Sumber primer tidak dicantumkan: {entry['key']}"
    for correction in claims["koreksi_utama"]:
        assert set(correction.get("sumber", [])) <= set(claim_keys), "Koreksi merujuk sumber inti tak dikenal"
    update = claims.get("pembaruan_ruang_lingkup")
    if update:
        for field in ("tanggal", "jenis", "keputusan_pengguna", "status_persetujuan_pembimbing", "usulan_yang_digantikan", "perlakuan_temuan_historis", "keputusan_masih_dibahas", "hubungan_bibliografi"):
            assert field in update, f"Field pembaruan lingkup hilang: {field}"
        assert {"domain", "model", "model_id"} <= update["keputusan_pengguna"].keys()
        assert date.fromisoformat(update["tanggal"]) >= date.fromisoformat(claims["tanggal_audit"])
    for audit in bib.get("incremental_audits", []):
        assert set(audit["added_keys"]) <= set(bib_keys), "Pembaruan bibliografi merujuk key tak dikenal"
    return claims, bib


def render(claims: dict, bib: dict) -> str:
    core = {s["key"]: s for s in claims["sumber"]}
    counts = Counter(e["status"] for e in bib["entries"])
    depth_counts = Counter(e.get("evidence_depth", "not_recorded") for e in bib["entries"])
    update = claims.get("pembaruan_ruang_lingkup")
    report_date = max(claims["tanggal_audit"], bib.get("last_updated", bib["audit_date"]), update["tanggal"] if update else claims["tanggal_audit"])
    hash_rows = [[h(p.name), f"<code>{sha256(p.read_bytes()).hexdigest()}</code>"] for p in (CLAIMS, BIBLIOGRAPHY)]
    pieces = ["""<!doctype html>
<html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Laporan Audit Sumber Proposal — __REPORT_DATE__</title>
<style>
:root{color-scheme:light;--ink:#172c3b;--line:#c8d3d9;--muted:#52616b;--pale:#edf3f6}
*{box-sizing:border-box}body{margin:0;background:#f3f5f6;color:var(--ink);font:15px/1.55 Georgia,'Times New Roman',serif}
main{max-width:1160px;margin:32px auto;padding:38px 44px;background:white;border:1px solid var(--line)}
h1,h2,h3,nav,.eyebrow,.badge,th{font-family:Arial,sans-serif}h1{font-size:31px;line-height:1.2;margin:8px 0 14px}h2{font-size:22px;margin:34px 0 12px;border-bottom:2px solid var(--ink);padding-bottom:8px}h3{font-size:17px;margin:0 0 10px;line-height:1.4}
p{margin:10px 0}a{color:#124d79;text-decoration:underline;text-underline-offset:2px;overflow-wrap:anywhere}ul{padding-left:22px}li{margin:5px 0}.eyebrow{font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}.muted{color:var(--muted)}.notice{border-left:4px solid #405c6d;background:var(--pale);padding:12px 16px;margin:18px 0}.summary{display:flex;gap:12px;flex-wrap:wrap;margin:20px 0}.summary div{border:1px solid var(--line);padding:12px 18px;flex:1;min-width:170px}.summary strong{font:700 28px Arial,sans-serif;display:block}.summary span{font-size:13px}nav{font-size:13px;margin:18px 0;display:flex;flex-wrap:wrap;gap:10px 18px}
table{width:100%;border-collapse:collapse;margin:14px 0 22px;table-layout:fixed;font-size:13px}th,td{border:1px solid var(--line);padding:9px 10px;vertical-align:top;overflow-wrap:anywhere}th{background:var(--pale);text-align:left;font-size:12px}thead{display:table-header-group}tr{break-inside:avoid}table.metadata th:first-child,table.metadata td:first-child{width:18%}.corrections th:nth-child(1){width:22%}.corrections th:nth-child(2){width:13%}.corrections th:nth-child(3){width:32%}.corrections th:nth-child(4){width:33%}.source-card,.bib-entry{padding:18px 0;border-bottom:1px solid var(--line)}.source-card p{font-size:14px}.badge{display:inline-block;font-size:11px;border:1px solid var(--line);padding:3px 8px;background:var(--pale);margin:0 6px 5px 0}code{font:12px/1.4 Consolas,monospace;overflow-wrap:anywhere}.links{list-style:none;padding:0;margin:0}.links li{margin:5px 0}.key{color:var(--muted);font-size:12px}.small{font-size:12px}.toplink{font:12px Arial,sans-serif}.bib-index td:nth-child(1){width:20%}.bib-index td:nth-child(2){width:53%}.bib-index td:nth-child(3){width:27%}h2,h3{break-after:avoid}footer{margin-top:30px;border-top:1px solid var(--line);padding-top:14px;font-size:12px;color:var(--muted)}
@media(max-width:760px){main{margin:0;padding:24px 16px;border:0}h1{font-size:25px}table{font-size:11px}th,td{padding:6px}}
@page{size:A4;margin:15mm 13mm 17mm}@media print{body{background:white;font-size:10pt;color:black}main{border:0;margin:0;padding:0;max-width:none}nav,.screen-only,.toplink{display:none}h1{font-size:21pt}h2{font-size:15pt;margin-top:22pt}h3{font-size:11pt}table{font-size:8pt}th,td{padding:5pt}a{color:black}.summary strong{font-size:19pt}.source-card,.bib-entry{padding:10pt 0}.source-card p{font-size:9pt}.notice,th,.badge{background:#f0f0f0!important;print-color-adjust:exact}.badge{font-size:8pt}.links{font-size:8pt}.metadata{font-size:7.8pt}code{font-size:7.5pt}footer{font-size:8pt}.new-page{break-before:page}}
</style></head><body><main id="awal">
<div class="eyebrow">Paket bimbingan tesis · Audit sumber</div>
<h1>Laporan Audit Sumber Proposal</h1>
<p><strong>Audit klaim: __CLAIM_DATE__ · Audit bibliografi awal: __BIB_DATE__ · Pembaruan laporan: __REPORT_DATE__ · Asia/Jakarta.</strong> Laporan lokal ini membedakan bukti audit awal dari perubahan lingkup dan tambahan bibliografi setelah merge.</p>
<div class="notice">Audit metadata dan pemeriksaan klaim mempunyai cakupan berbeda. Status metadata yang dicocokkan tidak membuktikan seluruh klaim ilmiah, replikasi hasil, atau kelengkapan literatur. Laporan ini tidak menyatakan proposal telah disetujui pembimbing.</div>
<nav aria-label="Daftar isi"><a href="#ringkasan">Cakupan</a><a href="#koreksi">Koreksi klaim</a><a href="#sumber-inti">Sumber inti BAB I–II</a><a href="#metadata">Bibliografi lengkap</a><a href="#tindak-lanjut">Tindak lanjut</a><a href="#asal">Berkas asal</a></nav>
<p class="screen-only small">Untuk mencetak atau menyimpan PDF, gunakan Ctrl+P. Seluruh isi laporan tampil tanpa koneksi jaringan; membuka tautan sumber memerlukan akses ke situs masing-masing.</p>
"""]
    if update:
        selected = update["keputusan_pengguna"]
        pieces.append(f'<section id="pembaruan"><h2>Pembaruan lingkup — {h(date_label(update["tanggal"]))}</h2><div class="notice"><strong>Pilihan penulis saat ini:</strong> {h(selected["model"])} pada domain {h(selected["domain"])}. ID model: <code>{h(selected["model_id"])}</code>.<p>{h(update["status_persetujuan_pembimbing"])}</p></div>')
        pieces.append(f'<p>{h(update["jenis"])}</p><h3>Usulan sebelumnya yang digantikan</h3>' + bullets(update["usulan_yang_digantikan"]))
        pieces.append(f'<p>{h(update["perlakuan_temuan_historis"])}</p><p>{h(update["hubungan_bibliografi"])}</p></section>')
    pieces.append(f'<div class="summary"><div><strong>{len(core)}</strong><span>rujukan inti BAB I–II</span></div><div><strong>{len(bib["entries"])}</strong><span>entri metadata bibliografi</span></div><div><strong>{len(claims["koreksi_utama"]) + len(bib.get("chapter3_corrections", []))}</strong><span>catatan koreksi klaim / teori</span></div></div>')
    pieces.append('<section id="ringkasan"><h2>Cakupan dan batas verifikasi</h2>')
    pieces.append(f'<p><strong>BAB I–II.</strong> {h(claims["ruang_lingkup"])}</p><p>{h(claims["batas_verifikasi"])}</p>')
    pieces.append(f'<p><strong>Bibliografi dan BAB III.</strong> {h(bib["scope"])}</p><p>{h(bib["method"])}</p>')
    pieces.append(bullets(bib["limits"]))
    for incremental in bib.get("incremental_audits", []):
        references = ", ".join(f'<a href="#{ident("bib-", k)}"><code>{h(k)}</code></a>' for k in incremental["added_keys"])
        pieces.append(f'<h3>Pembaruan bibliografi {h(date_label(incremental["date"]))}</h3><p>{h(incremental["reason"])}</p><p><strong>Referensi tambahan:</strong> {references}. <strong>Entri audit sebelumnya dipertahankan:</strong> {h(incremental["preserved_prior_entries"])}.</p><p>{h(incremental["verification_scope"])}</p>')
    pieces.append(table(["Status entri metadata", "Jumlah", "Kode pada JSON"], [[h(STATUS_LABELS.get(k,k)),str(v),f'<code>{h(k)}</code>'] for k,v in counts.items()]))
    pieces.append(table(["Kedalaman bukti yang dicatat", "Jumlah entri"], [[h(DEPTH_LABELS.get(k, "Belum dicatat per entri" if k == "not_recorded" else k)),str(v)] for k,v in depth_counts.items()]))
    pieces.append('<p class="small muted">Jumlah pada dua tabel berbeda sudut pandang: status mencatat perubahan metadata, sedangkan kedalaman bukti menunjukkan bagian sumber yang diperiksa. Sumber inti BAB I–II juga mempunyai rincian bukti tersendiri di bawah.</p></section>')
    corrections = []
    for c in claims["koreksi_utama"]:
        urls = [core[k]["url"] for k in c.get("sumber", [])]
        references = "".join(f'<p><a href="#{ident("inti-", k)}"><code>{h(k)}</code></a></p>' for k in c.get("sumber", []))
        evidence = references + url_list(urls) if urls else "Penajaman definisi dan rancangan penelitian; bukan klaim dari satu publikasi."
        corrections.append([h(c["klaim_lama"]),h(c["putusan"]),h(c["tindakan"]),evidence])
    pieces.append(f'<section id="koreksi"><h2>Koreksi klaim BAB I–II — audit {h(date_label(claims["tanggal_audit"]))}</h2><p>Temuan berikut mencatat masalah pada draf sebelum audit awal. Uraian metodologi lama merupakan riwayat koreksi; keputusan model dan domain saat ini mengikuti pembaruan lingkup di atas.</p>')
    pieces.append(table(["Klaim pada draf sebelumnya", "Penilaian", "Koreksi / tindakan", "Sumber primer"], corrections, "corrections"))
    pieces.append(f'<h2>Koreksi teori BAB III — audit {h(date_label(bib["audit_date"]))}</h2>')
    pieces.append(table(["Masalah pada draf sebelumnya", "Perbaikan", "Sumber primer"], [[h(c["issue"]),h(c["action"]),url_list(c.get("sources", []))] for c in bib.get("chapter3_corrections", [])]))
    pieces.append(f'</section><section id="sumber-inti" class="new-page"><h2>Bukti untuk {len(core)} rujukan inti BAB I–II</h2><p>Rincian berikut mempertahankan batas penafsiran dan lokasi bukti dari audit {h(date_label(claims["tanggal_audit"]))}. Ringkasan bukti adalah parafrasa, bukan kutipan langsung. Pemakaian sumber dicatat menurut draf pada tanggal audit; bagian ini tidak menyatakan seluruh sumber diperiksa ulang setelah merge.</p>')
    for i,s in enumerate(claims["sumber"],1):
        pieces.append(f'<article class="source-card" id="{ident("inti-",s["key"])}"><h3>{i}. {h(s["judul"])}</h3><p class="key"><code>{h(s["key"])}</code> · <a href="#{ident("bib-",s["key"])}">Lihat metadata</a></p>')
        for field,label in [("jenis_bukti","Jenis bukti"),("versi","Versi"),("bagian","Lokasi bukti"),("bukti_parafrasa","Bukti"),("batas","Batas penafsiran"),("pemakaian","Pemakaian dalam draf pada tanggal audit awal")]:
            if s.get(field): pieces.append(f'<p><strong>{h(label)}:</strong> {h(s[field])}</p>')
        pieces.append(url_list(source_urls(s)) + '</article>')
    pieces.append('</section><section id="metadata" class="new-page"><h2>Seluruh entri audit bibliografi</h2><p>Nilai metadata dan perubahan sebelum–sesudah diambil dari JSON audit. Notasi BibTeX pada nama atau judul dipertahankan di tabel agar nilai dapat diperiksa kembali.</p>')
    index_rows = [[f'<a href="#{ident("bib-",e["key"])}"><code>{h(e["key"])}</code></a>',h(e["metadata"]["title"]).replace("{", "").replace("}", ""),h(STATUS_LABELS.get(e["status"],e["status"]))] for e in bib["entries"]]
    pieces.append(table(["Kunci sitasi", "Judul", "Status metadata"],index_rows,"bib-index"))
    for i,e in enumerate(bib["entries"],1):
        title = re.sub(r"[{}]", "", e["metadata"]["title"])
        pieces.append(f'<article class="bib-entry" id="{ident("bib-",e["key"])}"><h3>{i}. {h(title)}</h3><p class="key"><code>{h(e["key"])}</code></p>')
        pieces.append(f'<span class="badge">{h(STATUS_LABELS.get(e["status"],e["status"]))}</span><span class="badge">Jenis BibTeX: {h(e.get("type","—"))}</span>')
        if e.get("evidence_depth"):
            pieces.append(f'<span class="badge">{h(DEPTH_LABELS.get(e["evidence_depth"],e["evidence_depth"]))}</span>')
        pieces.append(f'<p><strong>Catatan verifikasi:</strong> {h(e["verification_note"])}</p>')
        pieces.append(f'<p class="small"><strong>Tanggal pemeriksaan entri:</strong> {h(date_label(e.get("verified_on", bib["audit_date"])))}.</p>')
        if "full_paper_read_in_this_audit" in e:
            read_label = "Ya" if e["full_paper_read_in_this_audit"] else "Tidak; bagian yang diperiksa mengikuti kedalaman bukti di atas"
            pieces.append(f'<p class="small"><strong>Seluruh naskah dibaca dalam audit metadata:</strong> {read_label}.</p>')
        pieces.append(f'<p class="small"><strong>Field dicatat sebagai diperiksa:</strong> {h(", ".join(e.get("verified_fields",[])))}</p>')
        metadata_rows = [[h(FIELD_LABELS.get(k,k)),link(v) if k == "url" else h(v)] for k,v in e["metadata"].items()]
        pieces.append(table(["Field", "Nilai metadata setelah audit"],metadata_rows,"metadata"))
        if e.get("changes"):
            pieces.append(table(["Field", "Sebelum", "Sesudah"],[[h(FIELD_LABELS.get(k,k)),h(c.get("before")),h(c.get("after"))] for k,c in e["changes"].items()]))
        else: pieces.append('<p class="small">Tidak ada perubahan metadata yang dicatat.</p>')
        pieces.append('<p><strong>Sumber primer:</strong></p>' + url_list(e["primary_source_urls"]))
        card = e.get("model_card_evidence")
        if card:
            pieces.append(f'<h3>Bukti tambahan dari kartu model</h3><p><strong>Tanggal:</strong> {h(date_label(card["verified_on"]))}. <strong>Kedalaman:</strong> {h(DEPTH_LABELS.get(card["evidence_depth"],card["evidence_depth"]))}.</p><p>{link(card["primary_source_url"])}</p>')
            pieces.append(table(["Field kartu model", "Fakta / batas verifikasi"], [[h(k),h(v)] for k,v in card["facts"].items()], "metadata"))
        extras = {k:v for k,v in e.items() if k not in {"key","metadata","status","type","evidence_depth","verification_note","verified_fields","changes","primary_source_urls","full_paper_read_in_this_audit","verified_on","model_card_evidence"}}
        if extras: pieces.append(f'<p class="small">Catatan tambahan: {h(json.dumps(extras,ensure_ascii=False))}</p>')
        pieces.append('<p class="toplink"><a href="#metadata">Kembali ke indeks bibliografi</a></p></article>')
    pieces.append('</section><section id="tindak-lanjut" class="new-page"><h2>Keputusan dan pemeriksaan berikutnya</h2>')
    if update:
        pieces.append(f'<h3>Hal yang masih dibahas setelah pilihan {h(date_label(update["tanggal"]))}</h3>' + bullets(update["keputusan_masih_dibahas"]))
        pieces.append(f'<h3>Catatan keputusan pada audit {h(date_label(claims["tanggal_audit"]))} — historis</h3><p>{h(update["perlakuan_temuan_historis"])}</p>')
    pieces.append(bullets(claims.get("keputusan_belum_final",[])))
    pieces.append(f'<p>{h(claims.get("catatan_integritas",""))}</p><h3>Penelusuran pelengkap pada audit awal</h3>')
    for s in claims.get("penelusuran_pelengkap",[]):
        if "kueri" in s:
            pieces.append(f'<p><strong>Kueri:</strong> <code>{h(s["kueri"])}</code><br><strong>Domain:</strong> {h(", ".join(s.get("domain",[])))}<br>{h(s.get("catatan",""))}</p>')
        else:
            pieces.append(f'<p>{link(s["url"],s.get("judul"))}<br><strong>Status:</strong> {h(s.get("status",""))}<br>{h(s.get("alasan",""))}</p>')
    pieces.append('</section><section id="asal"><h2>Berkas asal dan reproduksi laporan</h2>')
    for path in (CLAIMS, BIBLIOGRAPHY, ROOT / "buat_laporan_audit.py"):
        pieces.append(f'<p><a href="{quote(path.name)}">{h(path.name)}</a></p>')
    integration = ROOT / "integrasi-github-2026-10-09.json"
    if update and integration.is_file():
        pieces.append(f'<p><a href="{quote(integration.name)}">{h(integration.name)}</a> — catatan keputusan integrasi; bukan bukti verifikasi ulang sumber.</p>')
    pieces.append('<p class="small">Bangun ulang dari folder paket dengan <code>python buat_laporan_audit.py</code>. Generator memeriksa skema minimal, jumlah entri, rujukan internal, dan bentuk URL. Generator tidak menguji ulang ketersediaan situs sumber.</p>')
    pieces.append(table(["Berkas sumber", "SHA-256 snapshot yang dirender"],hash_rows))
    pieces.append('</section><footer>Laporan untuk pemeriksaan dan diskusi bimbingan. Klaim metodologis tetap harus diuji pada data serta perangkat yang ditetapkan. Dokumen ini tidak memuat hasil eksperimen tesis baru.</footer></main></body></html>')
    return "\n".join(pieces).replace("__CLAIM_DATE__", date_label(claims["tanggal_audit"])).replace("__BIB_DATE__", date_label(bib["audit_date"])).replace("__REPORT_DATE__", date_label(report_date))


class Inspector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids: list[str] = []
        self.links: list[str] = []
        self.classes: Counter = Counter()
        self.embedded_remote_resources: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a: self.ids.append(a["id"])
        if tag == "a" and "href" in a: self.links.append(a["href"])
        self.classes.update(a.get("class", "").split())
        if tag in {"script","img","iframe","link"}:
            value = a.get("src") or a.get("href") or ""
            if value.startswith(("https://","http://")):
                self.embedded_remote_resources.append(value)


def validate(html: str, claims: dict, bib: dict) -> dict:
    parsed = Inspector()
    parsed.feed(html)
    assert len(parsed.ids) == len(set(parsed.ids)), "ID HTML berulang"
    assert parsed.classes["bib-entry"] == len(bib["entries"])
    assert parsed.classes["source-card"] == len(claims["sumber"])
    assert not parsed.embedded_remote_resources, "Ada sumber daya tampilan dari jaringan"
    external, internal, local = [], [], []
    for href in parsed.links:
        if href.startswith("#"):
            assert href[1:] in parsed.ids, f"Anchor rusak: {href}"
            internal.append(href)
        elif urlparse(href).scheme:
            p = urlparse(href)
            assert p.scheme in {"http", "https"} and p.netloc, f"URL rusak: {href}"
            external.append(href)
        else:
            assert (ROOT / unquote(href)).is_file(), f"Berkas lokal hilang: {href}"
            local.append(href)
    return {
        "schema_version":1, "audit_date":claims["tanggal_audit"],
        "bibliography_initial_audit_date":bib["audit_date"],
        "bibliography_last_updated":bib.get("last_updated",bib["audit_date"]),
        "scope_update_date":claims.get("pembaruan_ruang_lingkup",{}).get("tanggal"),
        "historical_scope_preserved":bool(claims.get("pembaruan_ruang_lingkup")),
        "current_user_selection":claims.get("pembaruan_ruang_lingkup",{}).get("keputusan_pengguna"),
        "report":OUTPUT.name, "source_schema_validation":"passed",
        "core_sources":parsed.classes["source-card"], "bibliography_entries":parsed.classes["bib-entry"],
        "metadata_status_counts":dict(Counter(e["status"] for e in bib["entries"])),
        "evidence_depth_counts":dict(Counter(e.get("evidence_depth","not_recorded") for e in bib["entries"])),
        "claim_corrections":len(claims["koreksi_utama"]),
        "theory_corrections":len(bib.get("chapter3_corrections",[])),
        "external_link_occurrences":len(external), "unique_external_urls":len(set(external)),
        "internal_links_checked":len(internal), "local_links_checked":len(local),
        "invalid_links":[], "embedded_remote_resources":[],
        "source_sha256":{p.name:sha256(p.read_bytes()).hexdigest() for p in (CLAIMS,BIBLIOGRAPHY)},
        "verification_limit":"Pemeriksaan lokal: skema minimal, count, target anchor/berkas, dan sintaks URL. Bukan pemeriksaan HTTP ulang atau validasi seluruh klaim ilmiah.",
    }


def main() -> None:
    claims,bib = load_inputs()
    html = render(claims,bib)
    result = validate(html,claims,bib)
    OUTPUT.write_text(html,encoding="utf-8",newline="\n")
    VALIDATION.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
