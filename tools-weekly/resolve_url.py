import sys, json, os
from playwright.sync_api import sync_playwright
LINKS = json.load(open(sys.argv[1]))   # {"key": "link", ...}
OUT = sys.argv[2]
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")
res = json.load(open(OUT)) if os.path.exists(OUT) else {}
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    ctx = b.new_context(user_agent=UA, locale="ko-KR", viewport={"width":1440,"height":1000})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg = ctx.new_page()
    for k, link in LINKS.items():
        try:
            pg.goto(link, wait_until="domcontentloaded", timeout=45000)
            pg.wait_for_timeout(4500)
            res[k] = {"real_url": pg.url, "text": pg.inner_text("body")[:9000]}
            print(k, "OK", pg.url[:90], flush=True)
        except Exception as e:
            print(k, "FAIL", e, flush=True)
    b.close()
json.dump(res, open(OUT,"w"), ensure_ascii=False, indent=1)
