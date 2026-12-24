import sys
from playwright.sync_api import sync_playwright
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    ctx = b.new_context(user_agent=UA, locale="ko-KR", viewport={"width":1440,"height":1200})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg = ctx.new_page()
    for board in ("m_71","m_72"):
        try:
            pg.goto(f"https://www.molit.go.kr/USR/NEWS/{board}/lst.jsp", wait_until="domcontentloaded", timeout=45000)
            pg.wait_for_timeout(4500)
            rows = pg.locator("table tbody tr")
            print(f"===== {board} rows={rows.count()} =====", flush=True)
            for i in range(min(rows.count(), 20)):
                print(rows.nth(i).inner_text().replace("\n"," | ")[:170], flush=True)
        except Exception as e:
            print(f"{board} FAIL {e}", flush=True)
    b.close()
