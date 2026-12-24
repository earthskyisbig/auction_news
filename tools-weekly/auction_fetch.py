import sys
from playwright.sync_api import sync_playwright
OUT=sys.argv[1]
UA=("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")
TASKS=[("ggi","https://www.ggi.co.kr/",7000),
       ("ggi_news","https://www.ggi.co.kr/bbs/board.php?bo_table=column",7000),
       ("onbid","https://www.onbid.co.kr/op/ppa/plnmmnpcstat/publicAnnounceList.do",8000),
       ("jeongbo","https://cleanup.seoul.go.kr/",7000)]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    ctx=b.new_context(user_agent=UA, locale="ko-KR", viewport={"width":1440,"height":1200})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    for name,url,wait in TASKS:
        try:
            pg.goto(url, wait_until="domcontentloaded", timeout=45000)
            pg.wait_for_timeout(wait)
            t=pg.inner_text("body")
            open(f"{OUT}/{name}.txt","w").write(t[:15000])
            print(f"=== {name} OK {len(t)}자 ===", flush=True)
        except Exception as e:
            print(f"=== {name} FAIL {str(e)[:120]} ===", flush=True)
    b.close()
