import importlib.util, json, os, sys, time, urllib.request, ctypes
from pathlib import Path
import nbformat
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from PIL import ImageGrab
root=Path.cwd();work=root/'.jupyter_capture';shots=work/'jupyter_update_shots';shots.mkdir(exist_ok=True)
ids=['P1Q2','P1Q5','P1Q9','P1Q10','P1Q11','P1Q12','P1Q14','P1Q15','P1Q16','P1Q17','P1Q18','P2Q1','P2Q4','P2Q6','P2Q7','P2Q8','P2Q10','P2Q11','P2Q12','P2Q13','P2Q14','P2Q15','P2Q16','P2Q17','P2Q18']
spec=importlib.util.spec_from_file_location('qrun_specs',root/'qrun_specs.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
setup="import os, sys\nos.environ['OPENBLAS_NUM_THREADS']='1'\nfrom pathlib import Path\nsys.path.insert(0, str(Path.cwd().parent))\nimport qrun_specs as _q\nm=_q.m\nBASE=_q.BASE\nCOUNTRIES=_q.COUNTRIES\ntime=_q.time\napriori=_q.apriori\nfpgrowth=_q.fpgrowth\nassociation_rules=_q.association_rules"
opts=Options();opts.add_argument(f'--user-data-dir={work}/chrome-profile-update');opts.add_argument('--disable-infobars');opts.add_argument('--disable-session-crashed-bubble')
d=webdriver.Chrome(options=opts);ctypes.windll.user32.ShowWindow(ctypes.windll.user32.GetForegroundWindow(),3);time.sleep(.5);log=[]
def close_kernel(q):
 try:
  ss=json.load(urllib.request.urlopen('http://127.0.0.1:8890/api/sessions?token=lab1capture',timeout=10))
  for s in ss:
   if Path(s.get('path','')).name==f'{q}.ipynb':
    urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:8890/api/sessions/{s['id']}?token=lab1capture",method='DELETE'),timeout=10).read()
 except Exception as e: print('cleanup warning',q,type(e).__name__,flush=True)
try:
 for q in ids:
  cells=[nbformat.v4.new_code_cell(setup),nbformat.v4.new_code_cell(m.specs[q][1])]
  nb=nbformat.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Python 3 (ipykernel)','language':'python','name':'python3'}})
  nbformat.write(nb,work/f'{q}.ipynb')
  d.get(f'http://127.0.0.1:8890/notebooks/{q}.ipynb?token=lab1capture')
  WebDriverWait(d,60).until(lambda _d:len(_d.find_elements(By.CSS_SELECTOR,'.jp-CodeCell'))==2)
  time.sleep(.6)
  for idx,cell in enumerate(d.find_elements(By.CSS_SELECTOR,'.jp-CodeCell')):
   cell.find_element(By.CSS_SELECTOR,'.cm-content').click();cell.send_keys(Keys.CONTROL,Keys.ENTER)
   if idx==0:
    WebDriverWait(d,60).until(lambda _d:'[*]' not in _d.find_element(By.TAG_NAME,'body').text)
  try:
   WebDriverWait(d,180).until(lambda _d:'Đặng Minh Bảo' in _d.find_element(By.TAG_NAME,'body').text or 'Traceback' in _d.find_element(By.TAG_NAME,'body').text)
   WebDriverWait(d,180).until(lambda _d:'[*]' not in _d.find_element(By.TAG_NAME,'body').text)
  except Exception: pass
  body=d.find_element(By.TAG_NAME,'body').text
  status='ERROR' if 'Traceback' in body else ('OK' if 'Đặng Minh Bảo' in body else 'NO_OUTPUT')
  if status=='OK':
   d.find_element(By.TAG_NAME,'body').send_keys(Keys.END);time.sleep(1)
   sx=ctypes.windll.user32.GetSystemMetrics(0)//2;sy=ctypes.windll.user32.GetSystemMetrics(1)-2
   ctypes.windll.user32.SetCursorPos(sx,sy);time.sleep(.5)
   ImageGrab.grab().save(shots/f'{q}_output.png')
  else: ImageGrab.grab().save(work/'failed'/f'{q}_update.png')
  close_kernel(q);log.append((q,status,body[-500:]));print(q,status,'scrolled capture saved',flush=True)
finally:d.quit()
(work/'update_status.txt').write_text('\n'.join(f'{q}\t{status}\t{body}' for q,status,body in log),encoding='utf-8')
print('SUCCESS',sum(s=='OK' for _,s,_ in log),'of',len(ids),'screenshots',len(list(shots.glob('*.png'))),flush=True)
