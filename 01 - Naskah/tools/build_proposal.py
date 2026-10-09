"""Rebuild the canonical proposal with local MiKTeX; preserve all source files."""
from pathlib import Path
import subprocess
import shutil
import json

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / '01 - Naskah/Proposal (LaTeX MKA)'
OUT = ROOT / '05 - Bimbingan/Paket Bimbingan 2026-10'
LOGS = OUT / 'verifikasi'
LOGS.mkdir(parents=True, exist_ok=True)
steps = [
    ['pdflatex','-interaction=nonstopmode','-halt-on-error','LAPORAN_TESIS.tex'],
    ['bibtex','LAPORAN_TESIS'],
    ['makeindex','-s','LAPORAN_TESIS.ist','-t','LAPORAN_TESIS.glg','-o','LAPORAN_TESIS.gls','LAPORAN_TESIS.glo'],
    ['makeindex','-s','LAPORAN_TESIS.ist','-t','LAPORAN_TESIS.alg','-o','LAPORAN_TESIS.acr','LAPORAN_TESIS.acn'],
    ['pdflatex','-interaction=nonstopmode','-halt-on-error','LAPORAN_TESIS.tex'],
    ['pdflatex','-interaction=nonstopmode','-halt-on-error','LAPORAN_TESIS.tex'],
]
records=[]
for i, command in enumerate(steps, 1):
    result = subprocess.run(command,cwd=PROJECT,capture_output=True,text=True,encoding='utf-8',errors='replace')
    log = LOGS / f'{i:02}-{command[0]}.txt'
    log.write_text(result.stdout+'\n'+result.stderr,encoding='utf-8')
    records.append({'command':command,'exit_code':result.returncode,'log':str(log.relative_to(ROOT))})
    print(f'{i}/{len(steps)} {command[0]}: exit {result.returncode}',flush=True)
    if result.returncode:
        print((result.stdout+'\n'+result.stderr)[-5000:])
        raise SystemExit(result.returncode)
(LOGS/'build-commands.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
audit = subprocess.run(['python',str(Path(__file__).with_name('audit_proposal.py'))],cwd=ROOT)
if audit.returncode:
    raise SystemExit('Audit flagged issues; inspect audit-struktur.json before packaging.')
shutil.copy2(PROJECT/'LAPORAN_TESIS.pdf',OUT/'Proposal Tesis - Bimbingan 2026-10-08.pdf')
print('PDF compiled and structural audit passed.')
