"""Check manuscript integrity without treating checks as factual verification."""
from pathlib import Path
import collections
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / '01 - Naskah' / 'Proposal (LaTeX MKA)'
OUT = ROOT / '05 - Bimbingan' / 'Paket Bimbingan 2026-10'


def uncomment(text):
    return re.sub(r'(?<!\\)%[^\n]*', '', text)


files = [PROJECT / 'LAPORAN_TESIS.tex', PROJECT / 'CONFIG_TESIS.tex',
         PROJECT / 'GLOSARIUM.tex', PROJECT / 'Contents/Status_Bimbingan.tex',
         PROJECT / 'Contents/Abstrak_ID.tex', PROJECT / 'Contents/Abstract_EN.tex',
         PROJECT / 'Contents/Diagram_Arsitektur.tex']
files += [PROJECT / f'Contents/BAB_{i}.tex' for i in range(1, 6)]
texts = {str(p.relative_to(ROOT)): uncomment(p.read_text(encoding='utf-8-sig')) for p in files}
combined = '\n'.join(texts.values())
bib = (PROJECT / 'referensi.bib').read_text(encoding='utf-8-sig')
keys = re.findall(r'@\w+\s*\{\s*([^,]+),', bib)
cited = sorted({k.strip() for group in re.findall(r'\\cite\w*\*?(?:\[[^]]*\])*\{([^}]+)\}', combined) for k in group.split(',')})
labels = re.findall(r'\\label\{([^}]+)\}', combined)
refs = set(re.findall(r'\\(?:ref|eqref|autoref)\{([^}]+)\}', combined))
glossary_keys = set(re.findall(r'\\new(?:acronym|glossaryentry)\{([^}]+)\}', combined))
glossary_used = set(re.findall(r'\\[Gg]ls\w*\{([^}]+)\}', combined))
forbidden = ['29 Februari 2018', 'Nama Penguji Pertama', 'Nama Penguji Kedua',
             'Anemia ditandai', 'Belum ada penelitian pada venue bereputasi',
             'tanpa RAG, sedangkan']
findings = []
for filename, text in texts.items():
    for phrase in forbidden:
        if phrase in text:
            findings.append({'file': filename, 'phrase': phrase})
logpath = PROJECT / 'LAPORAN_TESIS.log'
log = logpath.read_text(encoding='utf-8', errors='replace') if logpath.exists() else ''
warnings = [line.strip() for line in log.splitlines() if any(s in line for s in
            ['undefined', 'multiply defined', 'Overfull', 'LaTeX Error', 'Fatal error', 'Rerun to get'])]
checks = {
    'missing_citation_keys': sorted(set(cited) - set(keys)),
    'duplicate_bibliography_keys': [k for k, n in collections.Counter(keys).items() if n > 1],
    'missing_labels': sorted(refs - set(labels)),
    'duplicate_labels': [k for k, n in collections.Counter(labels).items() if n > 1],
    'missing_glossary_entries': sorted(glossary_used - glossary_keys),
    'forbidden_stale_content': findings,
    'build_attention': warnings,
}
result = {
    'revision_date': '2026-10-08',
    'scope': 'Active proposal source only; not archived templates or the unfinished thesis project.',
    'limits': 'Structural checks do not prove factual accuracy, novelty, institutional acceptance, or experimental results.',
    'bibliography_entries': len(keys), 'cited_entries': len(cited),
    'unused_bibliography_keys': sorted(set(keys) - set(cited)),
    'checks': checks,
    'source_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files + [PROJECT / 'referensi.bib']},
}
OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'audit-struktur.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({k: v for k, v in result.items() if k != 'source_sha256'}, ensure_ascii=True, indent=2))
raise SystemExit(1 if any(checks.values()) else 0)
