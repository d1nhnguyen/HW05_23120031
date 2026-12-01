#!/usr/bin/env python3
"""Chụp toàn trang danh sách issue lọc theo nhãn HW05 và trang của từng issue (repo công khai, không đăng nhập)
→ bugs/screenshots_github/. Cách làm giống scripts/issue_shots.py của HW03 (Selenium + Chrome headless).

Dùng:  <python có selenium> scripts/bugs/chup_issue.py 116 117 118 119
"""
import base64, os, sys, time
from selenium import webdriver

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'bugs', 'screenshots_github')
REPO = 'https://github.com/d1nhnguyen/eshop-sut/issues'


def shot(d, url, name, ready):
    d.get(url)
    for _ in range(40):
        if d.execute_script(ready):
            break
        time.sleep(0.5)
    time.sleep(2.5)
    h = d.execute_script('return Math.min(document.documentElement.scrollHeight, 16000)')
    d.execute_cdp_cmd('Emulation.setDeviceMetricsOverride', {'width': 1280, 'height': h, 'deviceScaleFactor': 1, 'mobile': False})
    time.sleep(1.5)
    png = d.execute_cdp_cmd('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': True})['data']
    d.execute_cdp_cmd('Emulation.clearDeviceMetricsOverride', {})
    open(os.path.join(OUT, name), 'wb').write(base64.b64decode(png))
    print(name, h, flush=True)


def main():
    nums = [int(x) for x in sys.argv[1:]]
    os.makedirs(OUT, exist_ok=True)
    o = webdriver.ChromeOptions()
    o.add_argument('--headless=new'); o.add_argument('--window-size=1280,900'); o.add_argument('--lang=en-US')
    d = webdriver.Chrome(options=o)
    try:
        shot(d, REPO + '?q=is%3Aissue%20label%3AHW05', 'danh_sach_nhan_HW05.png',
             "return document.body.innerText.includes('BUG-7')")
        for n in nums:
            shot(d, f'{REPO}/{n}', f'issue_{n}.png',
                 "return !!document.querySelector('[data-testid=\"issue-body\"], .js-comment-body')")
    finally:
        d.quit()


if __name__ == '__main__':
    main()
