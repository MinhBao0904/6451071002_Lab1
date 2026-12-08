from pathlib import Path
from copy import deepcopy
from docx import Document
from docx.text.paragraph import Paragraph
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

root=Path.cwd()
src=root/'BAO_CAO_THUC_HANH_LAB1_JUPYTER_HOAN_CHINH.docx'
out=root/'BAO_CAO_THUC_HANH_LAB1_JUPYTER_HOAN_CHINH_CAP_NHAT.docx'
shots=root/'.jupyter_capture'/'jupyter_update_shots'
ids=['P1Q2','P1Q5','P1Q9','P1Q10','P1Q11','P1Q12','P1Q14','P1Q15','P1Q16','P1Q17','P1Q18','P2Q1','P2Q4','P2Q6','P2Q7','P2Q8','P2Q10','P2Q11','P2Q12','P2Q13','P2Q14','P2Q15','P2Q16','P2Q17','P2Q18']
doc=Document(src)
qs=[p for p in doc.paragraphs if p.text.strip().startswith('Câu')]
if len(qs)!=36: raise RuntimeError(f'Expected 36 questions, found {len(qs)}')
all_ids=[f'P1Q{i}' for i in range(1,19)]+[f'P2Q{i}' for i in range(1,19)]
inserted=[]
for qid in ids:
    qi=all_ids.index(qid); heading=qs[qi]
    start=next(i for i,p in enumerate(doc.paragraphs) if p._p is heading._p)
    end=next((i for i,p in enumerate(doc.paragraphs) if i>start and p.text.strip().startswith('Câu')),len(doc.paragraphs))
    region=doc.paragraphs[start:end]
    images=[p for p in region if p._p.xpath('.//a:blip')]
    if not images: raise RuntimeError(f'{qid}: no existing Jupyter screenshot to pair with')
    image=shots/f'{qid}_output.png'
    if not image.exists(): raise RuntimeError(f'Missing updated output capture: {image}')
    anchor=images[-1]
    newp=Paragraph(__import__('docx').oxml.OxmlElement('w:p'),anchor._parent)
    anchor._p.addnext(newp._p)
    if anchor._p.pPr is not None: newp._p.insert(0,deepcopy(anchor._p.pPr))
    newp.alignment=WD_ALIGN_PARAGRAPH.CENTER
    newp.paragraph_format.keep_together=True
    newp.add_run().add_picture(str(image),width=Inches(6.1))
    inserted.append(qid)
doc.save(out)
check=Document(out)
print('output',out)
print('added scrolled images',len(inserted),inserted)
print('all question headings',sum(p.text.strip().startswith('Câu') for p in check.paragraphs))
print('inline images including existing cover artwork',len(check.inline_shapes))
print('file bytes',out.stat().st_size)
