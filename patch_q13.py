from pathlib import Path
import json
from copy import deepcopy
from docx import Document
from docx.text.paragraph import Paragraph

root=Path.cwd()
doc_path=root/'BAO_CAO_THUC_HANH_LAB1_HOAN_CHINH.docx'
notebook=json.loads((root/'notebooks'/'6451071002_LAB1_Bai7.ipynb').read_text(encoding='utf-8'))
code=''.join(''.join(c.get('source',[])) for c in notebook['cells'] if c['cell_type']=='code')
doc=Document(doc_path)
qs=[p for p in doc.paragraphs if p.text.strip().startswith('Câu')]
heading=qs[12]
paras=doc.paragraphs
hi=next(i for i,p in enumerate(paras) if p._p is heading._p)
placeholder=next(p for p in paras[hi+1:] if p.text.strip())
if placeholder.text.strip()!='….': raise RuntimeError(f'Expected untouched screenshot placeholder, got {placeholder.text!r}')
# Match the existing code paragraph style; preserve the original screenshot placeholder under this code.
style_source=next(p for p in doc.paragraphs if p.text.startswith('from pathlib import Path'))
p=Paragraph(__import__('docx').oxml.OxmlElement('w:p'),heading._parent)
heading._p.addnext(p._p)
if style_source.style: p.style=style_source.style
if style_source._p.pPr is not None: p._p.insert(0,deepcopy(style_source._p.pPr))
r=p.add_run(code)
if style_source.runs and style_source.runs[0]._r.rPr is not None: r._r.insert(0,deepcopy(style_source.runs[0]._r.rPr))
doc.save(doc_path)
check=Document(doc_path)
print('questions',sum(x.text.strip().startswith('Câu') for x in check.paragraphs))
print('images',len(check.inline_shapes),'screenshots on disk',len(list((root/'screenshots').glob('P*.png'))))
print('remaining placeholders',[(i,x.text.strip()) for i,x in enumerate(check.paragraphs) if x.text.strip() in ('….','…')])
print('Q1 VnExpress code present',any('class TextExtractor' in x.text for x in check.paragraphs))

