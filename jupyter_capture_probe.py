import importlib.util,time,nbformat
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from PIL import ImageGrab
root=Path.cwd(); scratch=root/'.jupyter_capture'; q='P1Q2'
spec=importlib.util.spec_from_file_location('qrun_specs',root/'qrun_specs.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
setup="import sys\nfrom pathlib import Path\nsys.path.insert(0, str(Path.cwd().parent))"
nb=nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell(setup),nbformat.v4.new_code_cell(m.specs[q][1])],metadata={'kernelspec':{'display_name':'Python 3 (ipykernel)','language':'python','name':'python3'}})
nbformat.write(nb,scratch/f'{q}.ipynb')
opts=Options();opts.add_argument(f'--user-data-dir={scratch}/chrome-profile');opts.add_argument('--disable-infobars')
d=webdriver.Chrome(options=opts)
try:
 d.get(f'http://127.0.0.1:8890/notebooks/{q}.ipynb?token=lab1capture')
 wait=WebDriverWait(d,30);wait.until(lambda _d:len(_d.find_elements(By.CSS_SELECTOR,'.jp-CodeCell'))==2);time.sleep(2)
 cells=d.find_elements(By.CSS_SELECTOR,'.jp-CodeCell')
 for c in cells:
  c.find_element(By.CSS_SELECTOR,'.cm-content').click();c.send_keys(Keys.CONTROL,Keys.ENTER);time.sleep(2)
 wait.until(lambda _d:'Đặng Minh Bảo' in d.find_element(By.TAG_NAME,'body').text)
 time.sleep(2);ImageGrab.grab().save(scratch/'jupyter_exec_probe.png')
 print('title',d.title,'success', 'Đặng Minh Bảo' in d.find_element(By.TAG_NAME,'body').text,'bodytail',d.find_element(By.TAG_NAME,'body').text[-400:])
finally:d.quit()
