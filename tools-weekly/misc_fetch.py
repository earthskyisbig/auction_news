import sys, os, re
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")
TASKS = [
    ("fsc", "https://www.fsc.go.kr/no010101", 6000),
    ("cofix", "https://portal.kfb.or.kr/fingoods/cofix.php", 7000),
    ("bok_mtg", "https://www.bok.or.kr/portal/singl/crncyPolicyDrcMtg/listYear.do?mtgSe=A&menuNo=200761", 6000),
    ("seoul_news", "https://www.seoul.go.kr/news/news_report.do", 6000),
]
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    ctx = b.new_context(user_agent=UA, locale="ko-KR", viewport={"width":1440,"height":1200}, accept_downloads=True)
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg = ctx.new_page()
    for name, url, wait in TASKS:
        try:
            pg.goto(url, wait_until="domcontentloaded", timeout=45000)
            pg.wait_for_timeout(wait)
            txt = pg.inner_text("body")
            open(f"{OUT}/{name}.txt","w").write(txt[:20000])
            print(f"=== {name} OK {len(txt)}자 ===", flush=True)
        except Exception as e:
            print(f"=== {name} FAIL {e} ===", flush=True)
    b.close()
