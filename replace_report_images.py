from pathlib import Path
from copy import deepcopy
from docx import Document
from docx.text.paragraph import Paragraph
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

root=Path.cwd()
src=root/'BAO_CAO_THUC_HANH_LAB1_HOAN_CHINH.docx'
out=root/'BAO_CAO_THUC_HANH_LAB1_JUPYTER_HOAN_CHINH.docx'
shots=root/'.jupyter_capture'/'jupyter_final_shots'
doc=Document(src)
qs=[p for p in doc.paragraphs if p.text.strip().startswith('Câu')]
if len(qs)!=36: raise RuntimeError(f'Expected 36 question headings, found {len(qs)}')
ids=[f'P1Q{i}' for i in range(1,19)]+[f'P2Q{i}' for i in range(1,19)]
replaced=0; extra=0; missing=[]
for qi,(heading,qid) in enumerate(zip(qs,ids)):
    start=next(i for i,p in enumerate(doc.paragraphs) if p._p is heading._p)
    end=next((i for i,p in enumerate(doc.paragraphs) if i>start and p.text.strip().startswith('Câu')),len(doc.paragraphs))
    region=doc.paragraphs[start:end]
    image_paras=[p for p in region if p._p.xpath('.//a:blip')]
    if qid=='P1Q13':
        if image_paras: raise RuntimeError('P1Q13 unexpectedly has an old screenshot')
        missing.append(qid)
        continue
    if len(image_paras)!=1: raise RuntimeError(f'{qid}: expected one terminal image, found {len(image_paras)}')
    main=shots/f'{qid}.png'
    if not main.exists(): raise RuntimeError(f'Missing Jupyter screenshot: {main}')
    image_para=image_paras[0]
    blips=image_para._p.xpath('.//a:blip')
    if len(blips)!=1: raise RuntimeError(f'{qid}: expected exactly one image relationship')
    rid=blips[0].get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
    doc.part.related_parts[rid]._blob=main.read_bytes()
    replaced+=1
    bottom=shots/f'{qid}_bottom.png'
    if bottom.exists():
        new_p=Paragraph(__import__('docx').oxml.OxmlElement('w:p'),image_para._parent)
        image_para._p.addnext(new_p._p)
        if image_para._p.pPr is not None: new_p._p.insert(0,deepcopy(image_para._p.pPr))
        new_p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        new_p.paragraph_format.keep_together=True
        new_p.add_run().add_picture(str(bottom),width=Inches(6.1))
        extra+=1

doc.save(out)
check=Document(out)
print('output',out)
print('questions',sum(p.text.strip().startswith('Câu') for p in check.paragraphs))
print('terminal images replaced',replaced)
print('additional Jupyter screenshots',extra)
print('total screenshot files inserted',replaced+extra)
print('unpictured question',missing)
print('inline shapes including original cover art',len(check.inline_shapes))
print('sections',len(check.sections),'tables',len(check.tables))
