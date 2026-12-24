import sys
from playwright.sync_api import sync_playwright
UA=("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    ctx=b.new_context(user_agent=UA, locale="ko-KR", viewport={"width":1440,"height":1400})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    pg.goto("https://www.seoul.go.kr/news/news_report.do", wait_until="domcontentloaded", timeout=45000)
    pg.wait_for_timeout(7000)
    links = pg.locator("a[href*='fnTbbsView']")
    print("링크 수:", links.count(), flush=True)
    for i in range(min(links.count(), 25)):
        a = links.nth(i)
        print(i, "|", (a.get_attribute("href") or "")[:60], "|", a.inner_text().strip().replace("\n"," ")[:110], flush=True)
    b.close()
