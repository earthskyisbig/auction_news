import sys, os, re, json
from playwright.sync_api import sync_playwright

BOARD = sys.argv[1]          # m_71 | m_72
WANT = set(sys.argv[2].split(","))   # 번호 목록
OUTDIR = sys.argv[3]
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")
base = f"https://www.molit.go.kr/USR/NEWS/{BOARD}/"

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    ctx = b.new_context(user_agent=UA, locale="ko-KR", viewport={"width":1440,"height":900},
                        accept_downloads=True)
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg = ctx.new_page()
    pg.goto(base+"lst.jsp", wait_until="domcontentloaded", timeout=40000)
    pg.wait_for_timeout(4000)
    rows = pg.locator("table tbody tr")
    links = {}
    for i in range(rows.count()):
        tds = rows.nth(i).locator("td")
        try:
            num = tds.nth(0).inner_text().strip()
        except Exception:
            continue
        if num in WANT:
            a = rows.nth(i).locator("a").first
            href = a.get_attribute("href") or ""
            links[num] = (a.inner_text().strip(), href)
    print("found:", {k: v[1] for k,v in links.items()}, flush=True)
    for num, (title, href) in links.items():
        url = href if href.startswith("http") else base + href.lstrip("./")
        pg.goto(url, wait_until="domcontentloaded", timeout=40000)
        pg.wait_for_timeout(3000)
        body = pg.inner_text("body")
        safe = re.sub(r'[^0-9A-Za-z가-힣]+','_', title)[:60]
        open(f"{OUTDIR}/{num}_{safe}_detail.txt","w").write(body[:12000])
        atts = pg.locator("a[href*='LCMS/DWN.jsp']")
        n = atts.count()
        print(f"{num} 첨부 {n}건", flush=True)
        for j in range(n):
            try:
                with pg.expect_download(timeout=90000) as di:
                    atts.nth(j).click()
                d = di.value
                fn = d.suggested_filename
                dest = f"{OUTDIR}/{num}_{j}_{fn}"
                d.save_as(dest)
                print("  saved", dest, flush=True)
            except Exception as e:
                print("  dl fail", j, e, flush=True)
    b.close()
