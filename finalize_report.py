from pathlib import Path
import importlib.util
from docx import Document
from docx.text.paragraph import Paragraph
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from copy import deepcopy

root=Path.cwd()
doc_path=root/'BAO_CAO_THUC_HANH_LAB1_HOAN_CHINH.docx'
spec_path=root/'qrun_specs.py'
spec=importlib.util.spec_from_file_location('qrun_specs',spec_path)
module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
doc=Document(doc_path)
# Preserve paragraph order, mapping the template's 6x6 slots to ordered operations in their corresponding notebook/function.
questions=[p for p in doc.paragraphs if p.text.strip().startswith('Câu')]
if len(questions)!=36:
    raise RuntimeError(f'Expected 36 question headings, found {len(questions)}')
ids=[]
for part in range(1,3):
    for q in range(1,19):
        if part==1: ids.append(f'P1Q{q}')
        else: ids.append(f'P2Q{q}')
# User-supplied absent VnExpress source data: leave its source/image placeholder untouched.
code_template=doc.paragraphs[33]
code_ppr=deepcopy(code_template._p.pPr)
code_rpr=deepcopy(code_template.runs[0]._r.rPr) if code_template.runs and code_template.runs[0]._r.rPr is not None else None
def clear_keep_ppr(p):
    for r in list(p.runs): p._p.remove(r._r)
def copy_code_style(p):
    if code_template.style: p.style=code_template.style
    if code_ppr is not None and p._p is not code_template._p:
        if p._p.pPr is not None: p._p.remove(p._p.pPr)
        p._p.insert(0,deepcopy(code_ppr))

def set_code(p,code):
    copy_code_style(p); clear_keep_ppr(p)
    r=p.add_run(code)
    if code_rpr is not None:
        r._r.insert(0,deepcopy(code_rpr))

def insert_image_after(p,path):
    new_p=docx_p=Paragraph(__import__('docx').oxml.OxmlElement('w:p'),p._parent)
    p._p.addnext(new_p._p)
    new_p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    new_p.paragraph_format.keep_together=True
    new_p.add_run().add_picture(str(path),width=Inches(6.1))
    return new_p

# Run backwards so paragraph objects and original next-paragraph relationships remain stable.
for heading,qid in reversed(list(zip(questions,ids))):
    if qid=='P1Q13':
        continue
    code=module.specs[qid][1]
    # First non-empty paragraph after this heading is its existing code or the corresponding fill-in marker.
    paras=doc.paragraphs
    hi=next(i for i,p in enumerate(paras) if p._p is heading._p)
    target=None
    for p in paras[hi+1:]:
        if p.text.strip():
            target=p; break
    if target is None: raise RuntimeError(f'No code placeholder for {qid}')
    set_code(target,code)
    # Câu 1 already has a dedicated screenshot marker in the current report. Use it in place.
    if qid=='P1Q1':
        marker=None
        after=doc.paragraphs[next(i for i,p in enumerate(doc.paragraphs) if p._p is target._p)+1:]
        for p in after:
            if p.text.strip():
                if 'Chụp hình kết quả' in p.text: marker=p
                break
        if marker is None: raise RuntimeError('C1 screenshot marker not found')
        clear_keep_ppr(marker)
        marker.alignment=WD_ALIGN_PARAGRAPH.CENTER
        marker.add_run().add_picture(str(root/'screenshots'/f'{qid}.png'),width=Inches(6.1))
    else:
        insert_image_after(target,root/'screenshots'/f'{qid}.png')

doc.save(doc_path)
# Reload and audit counts in the produced Word file.
check=Document(doc_path)
print('saved',doc_path)
print('question headings',sum(p.text.strip().startswith('Câu') for p in check.paragraphs))
print('inline screenshots',len(check.inline_shapes))
print('missing-source placeholder present',any(p.text.strip().startswith('Câu 1') for p in check.paragraphs) and any(p.text.strip() in ('….','…') for p in check.paragraphs))
print('paragraphs',len(check.paragraphs))



