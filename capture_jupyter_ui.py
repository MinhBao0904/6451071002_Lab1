import importlib.util, json, os, sys, time, urllib.request
from pathlib import Path
import nbformat
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from PIL import ImageGrab
import ctypes
root=Path.cwd(); work=root/'.jupyter_capture'; shots=work/'jupyter_final_shots'; shots.mkdir(exist_ok=True)
failshots=work/'failed'; failshots.mkdir(exist_ok=True)
spec=importlib.util.spec_from_file_location('qrun_specs',root/'qrun_specs.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
all_ids=[f'P1Q{i}' for i in range(1,19) if i!=13]+[f'P2Q{i}' for i in range(1,19)]
ids=sys.argv[1:] or all_ids
setup="import os, sys\nos.environ['OPENBLAS_NUM_THREADS']='1'\nfrom pathlib import Path\nsys.path.insert(0, str(Path.cwd().parent))\nimport qrun_specs as _q\nm=_q.m\nBASE=_q.BASE\nCOUNTRIES=_q.COUNTRIES\ntime=_q.time\napriori=_q.apriori\nfpgrowth=_q.fpgrowth\nassociation_rules=_q.association_rules"
opts=Options();opts.add_argument(f'--user-data-dir={work}/chrome-profile-jupyter3');opts.add_argument('--disable-infobars');opts.add_argument('--disable-session-crashed-bubble')
d=webdriver.Chrome(options=opts); log=[]
ctypes.windll.user32.ShowWindow(ctypes.windll.user32.GetForegroundWindow(),3)
time.sleep(.5)
def close_notebook_kernel(q):
 try:
  sessions=json.load(urllib.request.urlopen('http://127.0.0.1:8890/api/sessions?token=lab1capture',timeout=10))
  for s in sessions:
   if Path(s.get('path','')).name==f'{q}.ipynb':
    req=urllib.request.Request(f"http://127.0.0.1:8890/api/sessions/{s['id']}?token=lab1capture",method='DELETE')
    urllib.request.urlopen(req,timeout=10).read()
 except Exception as e: print('kernel cleanup warning',q,type(e).__name__,flush=True)
try:
 for q in ids:
  setup_cell=nbformat.v4.new_code_cell(setup)
  nb=nbformat.v4.new_notebook(cells=[setup_cell,nbformat.v4.new_code_cell(m.specs[q][1])],metadata={'kernelspec':{'display_name':'Python 3 (ipykernel)','language':'python','name':'python3'}})
  nbformat.write(nb,work/f'{q}.ipynb')
  d.get(f'http://127.0.0.1:8890/notebooks/{q}.ipynb?token=lab1capture')
  WebDriverWait(d,60).until(lambda _d:len(_d.find_elements(By.CSS_SELECTOR,'.jp-CodeCell'))==2)
  time.sleep(1)
  cells=d.find_elements(By.CSS_SELECTOR,'.jp-CodeCell')
  for cell in cells:
   editor=cell.find_element(By.CSS_SELECTOR,'.cm-content')
   editor.click();cell.send_keys(Keys.CONTROL,Keys.ENTER)
   if cell is cells[0]:
    WebDriverWait(d,60).until(lambda _d:'[*]' not in _d.find_element(By.TAG_NAME,'body').text)
   else:
    try: WebDriverWait(d,60).until(lambda _d:'[*]' in _d.find_element(By.TAG_NAME,'body').text or 'Traceback' in _d.find_element(By.TAG_NAME,'body').text)
    except Exception: pass
  try:
   WebDriverWait(d,180).until(lambda _d:'Đặng Minh Bảo' in _d.find_element(By.TAG_NAME,'body').text or 'Traceback' in _d.find_element(By.TAG_NAME,'body').text)
   WebDriverWait(d,180).until(lambda _d:'[*]' not in _d.find_element(By.TAG_NAME,'body').text)
  except Exception: pass
  time.sleep(2)
  try: d.find_elements(By.CSS_SELECTOR,'.jp-CodeCell .cm-content')[-1].send_keys(Keys.CONTROL,Keys.HOME)
  except Exception: pass
  body=d.find_element(By.TAG_NAME,'body').text
  status='ERROR' if 'Traceback' in body else ('OK' if 'Đặng Minh Bảo' in body else 'NO_OUTPUT')
  if status=='OK':
   ImageGrab.grab().save(shots/f'{q}.png')
   output_areas=d.find_elements(By.CSS_SELECTOR,'.jp-CodeCell .jp-OutputArea, .jp-CodeCell .output_area')
   if output_areas:
    rect=output_areas[-1].rect
    print(q,'output rect',rect,'window',d.get_window_size(),flush=True)
    if rect['y']+rect['height']>900:
     d.find_element(By.TAG_NAME,'body').send_keys(Keys.END);time.sleep(1)
     sx=ctypes.windll.user32.GetSystemMetrics(0)//2;sy=ctypes.windll.user32.GetSystemMetrics(1)-2
     ctypes.windll.user32.SetCursorPos(sx,sy);time.sleep(.5)
     ImageGrab.grab().save(shots/f'{q}_bottom.png')
  else: ImageGrab.grab().save(failshots/f'{q}.png')
  close_notebook_kernel(q)
  log.append((q,status,body[-1200:]))
  print(q,status,'saved',flush=True)
finally:
 d.quit()
(work/'capture_status.txt').write_text('\n'.join(f'{q}\t{st}\t{txt}' for q,st,txt in log),encoding='utf-8')
print('CAPTURE TOTAL',len(list(shots.glob('P*.png'))),'of',len(ids),flush=True)
