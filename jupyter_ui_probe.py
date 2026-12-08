from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from PIL import ImageGrab
from pathlib import Path
import time
opts=Options()
opts.add_argument('--user-data-dir=D:/Downloads/6451071002_Lab1/.jupyter_capture/chrome-profile')
opts.add_argument('--disable-infobars')
d=webdriver.Chrome(options=opts)
d.get('http://127.0.0.1:8890/lab?token=lab1capture'); time.sleep(8)
print('title=',d.title,'url=',d.current_url,'size=',d.get_window_size())
ImageGrab.grab().save('.jupyter_capture/jupyter_ui_probe.png')
time.sleep(15)
d.quit()

