import time,ctypes
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from PIL import ImageGrab
work=Path.cwd()/'.jupyter_capture';o=Options();o.add_argument(f'--user-data-dir={work}/chrome-profile-jupyter3');o.add_argument('--disable-session-crashed-bubble')
d=webdriver.Chrome(options=o);ctypes.windll.user32.ShowWindow(ctypes.windll.user32.GetForegroundWindow(),3)
d.get('http://127.0.0.1:8890/notebooks/P1Q6.ipynb?token=lab1capture');time.sleep(5)
d.find_element(By.TAG_NAME,'body').send_keys(Keys.PAGE_DOWN);time.sleep(1);ImageGrab.grab().save(work/'P1Q6_pagedown.png');d.quit()
