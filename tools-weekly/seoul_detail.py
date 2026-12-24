import sys, os, re
from playwright.sync_api import sync_playwright
NTT=sys.argv[1]; OUT=sys.argv[2]
UA=("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    ctx=b.new_context(user_agent=UA, locale="ko-KR", viewport={"width":1440,"height":1400}, accept_downloads=True)
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    pg.goto("https://www.seoul.go.kr/news/news_report.do", wait_until="domcontentloaded", timeout=45000)
    pg.wait_for_timeout(6000)
    pg.evaluate(f"fnTbbsView('{NTT}')")
    pg.wait_for_timeout(6000)
    body = pg.inner_text("body")
    open(f"{OUT}/seoul_{NTT}_detail.txt","w").write(body[:15000])
    print("본문", len(body), "자", flush=True)
    # 첨부: 링크 텍스트로 잡기
    links = pg.locator("a")
    for i in range(links.count()):
        t = (links.nth(i).inner_text() or "").strip()
        if re.search(r'\.(pdf|hwpx?|hwp)$', t, re.I):
            try:
                with pg.expect_download(timeout=90000) as di:
                    links.nth(i).click()
                d = di.value
                dest = os.path.join(OUT, f"seoul_{NTT}_{d.suggested_filename}")
                d.save_as(dest); print("saved", dest, flush=True)
            except Exception as e:
                print("dl fail", t, e, flush=True)
    b.close()
