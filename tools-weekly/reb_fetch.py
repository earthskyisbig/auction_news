import sys, re
from playwright.sync_api import sync_playwright
OUTDIR = sys.argv[1]
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")
URL = "https://www.reb.or.kr/r-one/portal/bbs/pres/searchBulletinPage.do"
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    ctx = b.new_context(user_agent=UA, locale="ko-KR", viewport={"width":1440,"height":1000}, accept_downloads=True)
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg = ctx.new_page()
    pg.goto(URL, wait_until="domcontentloaded", timeout=45000)
    pg.wait_for_timeout(5000)
    print(pg.inner_text("body")[:3000], flush=True)
    rows = pg.locator("table tbody tr")
    print("rows:", rows.count(), flush=True)
    for i in range(min(rows.count(), 8)):
        print(i, "|", rows.nth(i).inner_text().replace("\n"," / ")[:160], flush=True)
    # 첫 행(최신) 클릭
    import os
    for i in range(min(rows.count(), 5)):
        txt = rows.nth(i).inner_text()
        if "주간" in txt or "가격동향" in txt:
            rows.nth(i).locator("a").first.click()
            pg.wait_for_timeout(5000)
            print("=== DETAIL ===", flush=True)
            print(pg.inner_text("body")[:3000], flush=True)
            atts = pg.locator("a.atchFile")
            print("첨부", atts.count(), flush=True)
            for j in range(atts.count()):
                try:
                    with pg.expect_download(timeout=90000) as di:
                        atts.nth(j).click()
                    d = di.value
                    dest = os.path.join(OUTDIR, f"reb_{j}_{d.suggested_filename}")
                    d.save_as(dest); print("saved", dest, flush=True)
                except Exception as e:
                    print("dl fail", j, e, flush=True)
            break
    b.close()
