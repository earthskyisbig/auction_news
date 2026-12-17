import sys, json, re, os
from playwright.sync_api import sync_playwright
IDXS = [int(x) for x in sys.argv[1].split(",")]
OUT = sys.argv[2]
d = json.load(open("rss_all.json"))
inr = [x for x in d if x['kst'][:10] in ('2026-12-17','2026-12-18')]
seen = {}
for x in inr:
    k = re.sub(r'[^가-힣0-9]','',x['title'])[:28]
    seen.setdefault(k, x)
u = sorted(seen.values(), key=lambda z: z['kst'])
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")
res = {}
if os.path.exists(OUT):
    res = json.load(open(OUT))
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    ctx = b.new_context(user_agent=UA, locale="ko-KR", viewport={"width":1440,"height":1000})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg = ctx.new_page()
    for i in IDXS:
        a = u[i]
        try:
            pg.goto(a['link'], wait_until="domcontentloaded", timeout=45000)
            pg.wait_for_timeout(4500)
            real = pg.url
            txt = pg.inner_text("body")
            res[str(i)] = {"title": a['title'], "source": a['source'], "kst": a['kst'],
                           "real_url": real, "text": txt[:9000]}
            print(f"{i} OK {len(txt)}자 {real[:80]}", flush=True)
        except Exception as e:
            print(f"{i} FAIL {e}", flush=True)
    b.close()
json.dump(res, open(OUT,"w"), ensure_ascii=False, indent=1)
