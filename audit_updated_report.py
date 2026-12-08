from pathlib import Path
from docx import Document
from PIL import Image
from collections import Counter
root=Path.cwd();old=Document(root/'BAO_CAO_THUC_HANH_LAB1_JUPYTER_HOAN_CHINH.docx');new=Document(root/'BAO_CAO_THUC_HANH_LAB1_JUPYTER_HOAN_CHINH_CAP_NHAT.docx')
text=lambda d:[p.text for p in d.paragraphs if p.text]
hf=lambda d:[(tuple(p.text for p in s.header.paragraphs),tuple(p.text for p in s.footer.paragraphs)) for s in d.sections]
ids=[f'P1Q{i}' for i in range(1,19)]+[f'P2Q{i}' for i in range(1,19)]
updated=['P1Q2','P1Q5','P1Q9','P1Q10','P1Q11','P1Q12','P1Q14','P1Q15','P1Q16','P1Q17','P1Q18','P2Q1','P2Q4','P2Q6','P2Q7','P2Q8','P2Q10','P2Q11','P2Q12','P2Q13','P2Q14','P2Q15','P2Q16','P2Q17','P2Q18']
qs=[p for p in new.paragraphs if p.text.strip().startswith('Câu')]
errors=[]
for qid in updated:
 q=qs[ids.index(qid)];start=next(i for i,p in enumerate(new.paragraphs) if p._p is q._p);end=next((i for i,p in enumerate(new.paragraphs) if i>start and p.text.strip().startswith('Câu')),len(new.paragraphs));rel=[]
 for p in new.paragraphs[start:end]:rel += [b.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed') for b in p._p.xpath('.//a:blip')]
 expected=(root/'.jupyter_capture'/'jupyter_update_shots'/f'{qid}_output.png').read_bytes()
 if not rel or new.part.related_parts[rel[-1]]._blob!=expected: errors.append(qid)
shots=list((root/'.jupyter_capture'/'jupyter_update_shots').glob('*_output.png'))
statuslines=[x for x in (root/'.jupyter_capture'/'update_status.txt').read_text(encoding='utf-8').splitlines() if '\t' in x]
print('Nonempty text unchanged:',text(old)==text(new))
print('Header/footer paragraph text unchanged:',hf(old)==hf(new))
print('Question headings:',len(qs))
print('Inline pictures:',len(new.inline_shapes))
print('New scrolled pictures inserted:',len(shots))
print('New screenshot dimensions:',Counter(Image.open(p).size for p in shots))
print('Capture statuses:',Counter(x.split('\t',2)[1] for x in statuslines))
print('Image mapping errors:',errors)
print('Unchanged VnExpress placeholder:',any(p.text.strip()=='….' for p in new.paragraphs))
