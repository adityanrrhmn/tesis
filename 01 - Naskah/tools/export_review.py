"""Export active proposal chapters to DOCX with citeproc and explicit cross-references."""
from pathlib import Path
import re
import subprocess
import json
import shutil
import fitz
from docx import Document
from docx.shared import Cm, Pt
from docx.shared import RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / '01 - Naskah/Proposal (LaTeX MKA)'
TOOLS = Path(__file__).resolve().parent
VISUALS = ROOT / '05 - Bimbingan/Paket Bimbingan 2026-10/verifikasi'
VISUALS.mkdir(parents=True, exist_ok=True)

# Rasterize only the diagram and algorithm from the verified canonical PDF.
# These images preserve the exact printed content that Pandoc cannot represent.
pdf = fitz.open(PROJECT / 'LAPORAN_TESIS.pdf')
for page in pdf:
    blocks = page.get_text('blocks')
    if any('Korpus dokumentasi' in b[4] for b in blocks):
        start = min(b[1] for b in blocks if 'Korpus dokumentasi' in b[4] or 'Instruksi, aturan' in b[4]) - 12
        end = max(b[3] for b in blocks if 'Gambar 4.1:' in b[4]) + 5
        page.get_pixmap(matrix=fitz.Matrix(2.5,2.5),clip=fitz.Rect(105,start,534,end)).save(VISUALS/'diagram.png')
    if any('25: end procedure' in b[4] for b in blocks):
        start = min(b[1] for b in blocks if 'Algoritma 4.1 Eksekusi' in b[4]) - 10
        end = max(b[3] for b in blocks if 'end procedure' in b[4]) + 9
        page.get_pixmap(matrix=fitz.Matrix(2.5,2.5),clip=fitz.Rect(105,start,534,end)).save(VISUALS/'algoritma.png')
pdf.close()

def clean(text):
    text = re.sub(r'(?<!\\)%[^\n]*', '', text)
    glossary = {'ai':'AI','llm':'LLM','slm':'SLM','lora':'LoRA','peft':'PEFT','rag':'RAG',
                'api':'API','gpu':'GPU','nlp':'NLP','finetuning':r'\textit{fine-tuning}',
                'reranking':r'\textit{re-ranking}','workflow':r'\textit{workflow automation}'}
    text = re.sub(r'\\[Gg]ls\{([^}]+)\}', lambda m:glossary[m[1]], text)
    text = re.sub(r'\\(?:ref|eqref)\{([^}]+)\}', lambda m: label_number.get(m[1], m[1]), text)
    def equation(match):
        body = match[1]
        labels = re.findall(r'\\label\{([^}]+)\}', body)
        body = re.sub(r'\\label\{[^}]+\}', '', body)
        number = label_number.get(labels[0], '') if labels else ''
        if r'\begin{aligned}' in body:
            body=body.replace(r'\begin{aligned}','').replace(r'\end{aligned}','')
            equations=[part.replace('&','').strip() for part in body.split(r'\\') if part.strip()]
            rendered='\n'.join(r'\['+part+r'\]' for part in equations)
        else:
            rendered=r'\['+body+r'\]'
        return rendered + ('\n\nPersamaan ('+number+').\n' if number else '')
    text = re.sub(r'\\begin\{equation\}(.*?)\\end\{equation\}', equation, text, flags=re.S)
    def table_caption(match):
        body = match[0]
        labels = re.findall(r'\\label\{([^}]+)\}',body)
        if labels:
            number=label_number.get(labels[0], '')
            if number:
                body=body.replace(r'\caption{',r'\caption{Tabel '+number+'. ',1)
        return body
    text = re.sub(r'\\begin\{(?:longtable|table)\}.*?\\end\{(?:longtable|table)\}',table_caption,text,flags=re.S)
    text = re.sub(r'\\label\{[^}]+\}', '', text)
    text = text.replace(r'\input{Contents/Diagram_Arsitektur}',
                        r'\includegraphics[width=\linewidth]{'+(VISUALS/'diagram.png').as_posix()+'}')
    text = re.sub(r'\\begin\{algorithm\}.*?\\end\{algorithm\}',
                  lambda m: r'\includegraphics[width=\linewidth]{'+(VISUALS/'algoritma.png').as_posix()+'}', text, flags=re.S)
    # Pandoc does not consume longtable running headers. Keep only caption and first header.
    text = re.sub(r'\\endfirsthead.*?\\endlastfoot', '', text, flags=re.S)
    text = re.sub(r'\\endfirsthead.*?\\endfoot', '', text, flags=re.S)
    text = re.sub(r'\\(?:endhead|endfoot|endlastfoot)', '', text)
    # Unwrap resizebox while preserving its complete inner content.
    pattern = re.compile(r'\\resizebox\{[^}]*\}\{[^}]*\}\s*\{')
    while (match := pattern.search(text)):
        depth, i = 1, match.end()
        while i < len(text) and depth:
            if text[i] == '{' and text[i-1] != '\\': depth += 1
            elif text[i] == '}' and text[i-1] != '\\': depth -= 1
            i += 1
        text = text[:match.start()] + text[match.end():i-1] + text[i:]
    return text

aux = (PROJECT / 'LAPORAN_TESIS.aux').read_text(encoding='utf-8', errors='replace')
label_number = dict(re.findall(r'\\newlabel\{([^}]+)\}\{\{([^}]+)\}', aux))
chapters = [('Intisari','Abstrak_ID'),('Abstract','Abstract_EN'),
            ('BAB I — PENDAHULUAN','BAB_1'), ('BAB II — TINJAUAN PUSTAKA','BAB_2'),
            ('BAB III — DASAR TEORI','BAB_3'), ('BAB IV — METODOLOGI PENELITIAN','BAB_4'),
            ('BAB V — JADWAL PENELITIAN','BAB_5')]
config = (PROJECT / 'CONFIG_TESIS.tex').read_text(encoding='utf-8')
title = re.search(r'\\titleind\{([^}]+)\}',config)[1]
parts = [r'\documentclass{report}\begin{document}',
         r'\title{Proposal Tesis: '+title+r'}\author{Aditya Nurrohman — 25/574386/PPA/07244}\date{Revisi 9 Oktober 2026}\maketitle',
         r'\chapter*{Status draf bimbingan}',
         'Salinan Word untuk komentar. PDF LaTeX merupakan acuan tata halaman. Sitasi Word diproses dengan CSL APA edisi ke-7; PDF mempertahankan gaya penulis–tahun bawaan template. Keselarasan gaya akhir dikonfirmasi dengan pembimbing.',
         clean((PROJECT/'Contents/Status_Bimbingan.tex').read_text(encoding='utf-8'))]
for title, name in chapters:
    parts += [r'\chapter*{'+title+'}',clean((PROJECT/f'Contents/{name}.tex').read_text(encoding='utf-8'))]
parts += [r'\end{document}']
source = PROJECT/'_docx_src.tex'
source.write_text('\n\n'.join(parts),encoding='utf-8')
target = ROOT/'01 - Naskah/Proposal MKA - review.docx'
command = ['pandoc',str(source),'-f','latex','-t','docx','--standalone','--citeproc',
           '--bibliography',str(PROJECT/'referensi.bib'),'--csl',str(TOOLS/'apa.csl'),
           '-M','lang=id-ID','-M','reference-section-title=Daftar Pustaka','-o',str(target)]
result = subprocess.run(command,cwd=PROJECT,capture_output=True,text=True,encoding='utf-8',errors='replace')
print(result.stderr)
result.check_returncode()
doc = Document(target)
for section in doc.sections:
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.top_margin, section.bottom_margin = Cm(3), Cm(3)
    section.left_margin, section.right_margin = Cm(3), Cm(3)
    footer=section.footer.paragraphs[0]
    footer.alignment=1
    field=OxmlElement('w:fldSimple')
    field.set(qn('w:instr'),'PAGE')
    footer._p.append(field)
style = doc.styles['Normal']
style.font.name, style.font.size = 'Times New Roman', Pt(12)
style.paragraph_format.line_spacing = 1.15
for name,size in [('Heading 1',14),('Heading 2',12),('Heading 3',12)]:
    heading=doc.styles[name]
    heading.font.name='Times New Roman'
    heading.font.size=Pt(size)
    heading.font.color.rgb=RGBColor(0,0,0)
    heading.font.bold=True
    heading.paragraph_format.keep_with_next=True
doc.styles['Heading 1'].paragraph_format.page_break_before=True
for paragraph in doc.paragraphs:
    if paragraph._p.xpath('.//m:oMathPara'):
        paragraph.paragraph_format.keep_with_next=True
        paragraph.paragraph_format.keep_together=True
for table in doc.tables:
    header=OxmlElement('w:tblHeader')
    table.rows[0]._tr.get_or_add_trPr().append(header)
    for row in table.rows:
        no_split=OxmlElement('w:cantSplit')
        row._tr.get_or_add_trPr().append(no_split)
        for cell in row.cells:
            for para in cell.paragraphs:
                for run in para.runs:
                    run.font.size = Pt(10)
doc.save(target)
reader_copy=ROOT/'00 - Naskah Final (DOCX)'/'Proposal.docx'
reader_copy.parent.mkdir(parents=True,exist_ok=True)
shutil.copy2(target,reader_copy)
print(json.dumps({'output':str(target),'paragraphs':len(doc.paragraphs),'tables':len(doc.tables),'bytes':target.stat().st_size}))
