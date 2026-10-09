"""Package reviewed artifacts and record integrity checks without inventing research results."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile
import fitz
from docx import Document

ROOT=Path(__file__).resolve().parents[2]
PROJECT=ROOT/'01 - Naskah/Proposal (LaTeX MKA)'
OUT=ROOT/'05 - Bimbingan/Paket Bimbingan 2026-10'
audit=json.loads((OUT/'audit-struktur.json').read_text(encoding='utf-8'))
assert not any(audit['checks'].values()), 'Structural audit has unresolved issues.'
for path,digest in audit['source_sha256'].items():
    assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest, f'Source changed after build: {path}'

pdfname='Proposal Tesis - Bimbingan 2026-10-09.pdf'
docxname='Proposal Tesis - Bimbingan 2026-10-09.docx'
shutil.copy2(PROJECT/'LAPORAN_TESIS.pdf',OUT/pdfname)
shutil.copy2(ROOT/'01 - Naskah/Proposal MKA - review.docx',OUT/docxname)
pdf=fitz.open(OUT/pdfname)
word_pdf=fitz.open(OUT/'verifikasi/Proposal MKA - review.pdf')
brief=fitz.open(OUT/'Panduan Bimbingan.pdf')
doc=Document(OUT/docxname)
def page_checks(document):
    return {'pages':len(document),
            'near_blank_pages':[i+1 for i,p in enumerate(document) if len(p.get_text().strip())<8],
            'text_outside_page':[i+1 for i,p in enumerate(document) if any(
                b[0]<-1 or b[1]<-1 or b[2]>p.rect.width+1 or b[3]>p.rect.height+1
                for b in p.get_text('blocks'))]}
checks={
    'revision_date':'2026-10-09',
    'proposal_pdf':page_checks(pdf),
    'review_docx_render_libreoffice':page_checks(word_pdf),
    'briefing_pdf':page_checks(brief),
    'docx_tables':len(doc.tables),
    'docx_images':len(doc.inline_shapes),
    'docx_reference_paragraphs':len([p for p in doc.paragraphs if p.style.name=='Bibliography']),
    'docx_raw_tex_leaks':[p.text for p in doc.paragraphs if any(s in p.text for s in [r'\begin{',r'\label{',r'\operatorname'])],
    'bibliography_entries':audit['bibliography_entries'],
    'active_citation_keys':audit['cited_entries'],
    'structural_checks':audit['checks'],
    'visual_review':'Cover/status, abstracts, literature table, architecture, algorithm, experimental matrix, metric table, sample bibliography and DOCX equations inspected. Overlap in architecture and DOCX equation conversion issues corrected.',
    'known_template_notes':[
        'PDF uses apalike from the supplied class; full APA-7 compliance is not claimed.',
        'MiKTeX reports deprecated bahasa locale, harmless PDF bookmark substitutions, and an installed longtable infinite-glue warning. The latter is described by LaTeX project issue 1907; rendered tables were inspected.',
        'BibTeX apalike reports that volume and number cannot both be displayed for chen2024ragbench; verified metadata is retained.',
        'Word uses APA-7 CSL; abbreviated author lists remain explicitly abbreviated in source metadata.'
    ],
    'limits':'No model training, inference benchmark, dataset production, or final supervisory approval was performed. Readiness is for discussing the documented proposal and decisions; not a guarantee of accuracy, novelty, acceptance, or feasibility.',
    'format_reference_urls':['https://github.com/latex3/latex2e/issues/1907','https://raw.githubusercontent.com/citation-style-language/styles/master/apa.csl']
}
assert all(not checks[k]['text_outside_page'] and not checks[k]['near_blank_pages'] for k in ['proposal_pdf','review_docx_render_libreoffice','briefing_pdf'])
assert not checks['docx_raw_tex_leaks']
assert checks['docx_reference_paragraphs']==checks['active_citation_keys']
(OUT/'verifikasi-akhir.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')

source_files=['LAPORAN_TESIS.tex','CONFIG_TESIS.tex','ADDITIONAL_PACKAGES.tex','GLOSARIUM.tex',
              'referensi.bib','ugmtesis.cls','natbib.bst','logougm.png']
source_files += [f'Contents/BAB_{i}.tex' for i in range(1,6)]
source_files += [f'Contents/{name}.tex' for name in ['Abstrak_ID','Abstract_EN','Status_Bimbingan','Diagram_Arsitektur']]
source_zip=OUT/'Sumber LaTeX - 2026-10-09.zip'
with zipfile.ZipFile(source_zip,'w',zipfile.ZIP_DEFLATED) as z:
    for name in source_files: z.write(PROJECT/name,name)
    z.writestr('PETUNJUK.txt','Draf bimbingan 9 Oktober 2026. Main: LAPORAN_TESIS.tex; compiler pdfLaTeX. Jalankan pdflatex, bibtex, makeindex untuk glosarium dan akronim, lalu pdflatex dua kali. Sumber mempertahankan kelas prodi. Tidak memasukkan formulir pengesahan contoh, bab tesis yang tidak aktif, atau gambar hasil eksperimen template.\n')

(OUT/'MULAI DI SINI.txt').write_text(f'''PAKET BIMBINGAN TESIS - REVISI 8 OKTOBER 2026
Aditya Nurrohman | 25/574386/PPA/07244

1. {pdfname}
   Naskah utama {len(pdf)} halaman. PDF LaTeX adalah acuan tata halaman.
2. {docxname}
   Salinan untuk komentar; isi berasal dari sumber yang sama, tata halaman berbeda.
3. Panduan Bimbingan.pdf
   Empat halaman: ringkasan, koreksi penting, keputusan bimbingan, latihan tanya jawab.
4. Laporan Audit Sumber.html
   Buka dengan browser. Memuat tautan sumber primer serta batas kedalaman verifikasi.
5. Sumber LaTeX - 2026-10-09.zip
   Sumber aktif untuk kompilasi lokal atau unggah manual ke Overleaf.

YANG SUDAH DIKERJAKAN
Bab I-V, abstrak Indonesia/Inggris, diagram, matriks enam kondisi, endpoint TCR,
kontrol kebocoran, rencana statistik, jadwal relatif, dan metadata referensi direvisi.
{audit['bibliography_entries']} entri bibliografi diaudit; {audit['cited_entries']} disitasi dalam naskah aktif. Kompilasi dan integritas
sitasi, referensi silang, glosarium, serta tampilan sampel diperiksa.

YANG MASIH MENJADI KEPUTUSAN BIMBINGAN
Model utama Qwen3-4B-Instruct-2507 dan domain helpdesk internal sudah dipilih pengguna.
Yang masih dikonfirmasi: bahasa, sumber dan izin data, penelaah kedua, perangkat, kelayakan pilot,
target sampel dan ketelitian statistik, tenggat bootcamp/seminar, serta gaya sitasi akhir.
Pilihan pengguna dibedakan dari persetujuan final pembimbing. Tidak ada hasil eksperimen
atau data lapangan baru dalam paket ini. Akurasi mutlak dan persetujuan pembimbing
tidak dijanjikan; batas bukti ditulis dalam audit.

VERIFIKASI
verifikasi-akhir.json berisi hasil pemeriksaan artefak.
audit-struktur.json berisi hash sumber saat kompilasi.
MANIFEST-SHA256.json memungkinkan pemeriksaan perubahan berkas.
Arsip sebelum revisi berada di 07 - Arsip/sebelum-bimbingan-2026-10-08/ pada workspace.
''',encoding='utf-8')

names=[pdfname,docxname,'Panduan Bimbingan.pdf','Laporan Audit Sumber.html',source_zip.name,
       'MULAI DI SINI.txt','audit-bibliografi.json','audit-literatur-bab12.json',
       'audit-metodologi.json','audit-struktur.json','perangkat-teramati.json',
       'validasi-laporan-audit.json','verifikasi-akhir.json','buat_laporan_audit.py','integrasi-github-2026-10-09.json']
manifest={name:hashlib.sha256((OUT/name).read_bytes()).hexdigest() for name in names}
(OUT/'MANIFEST-SHA256.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
bundle=OUT.parent/'Paket Bimbingan 2026-10-09.zip'
with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED) as z:
    for name in names+['MANIFEST-SHA256.json']: z.write(OUT/name,name)
print(json.dumps({'pdf_pages':len(pdf),'docx_render_pages':len(word_pdf),'brief_pages':len(brief),
                  'bundle':str(bundle),'bytes':bundle.stat().st_size,'files':len(names)+1}))
