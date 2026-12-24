import json, time, sys, urllib.parse, urllib.request, email.utils, datetime, re, xml.etree.ElementTree as ET

QUERIES = [
    "부동산 정책", "서울 아파트 집값", "기준금리 주담대 금리", "재개발 재건축",
    "아파트 청약 분양", "법원경매 낙찰가율", "전세 전셋값 월세",
    "가계대출 주택담보대출 총량", "부동산 세금 공시가격 종부세", "지방 부동산 미분양",
    "국토교통부 주택공급", "아파트 거래량 매매", "오피스텔 상가 수익형부동산",
    "토지거래허가구역 규제지역", "부동산원 주간 아파트 가격동향", "신속통합기획 모아타운",
    "전세사기 임대차", "부동산 대책 LTV DSR", "입주물량 입주전망", "분양가상한제 분양가",
]
OUT = sys.argv[1]
items = []
seen = set()
for i, q in enumerate(QUERIES):
    url = "https://news.google.com/rss/search?q=" + urllib.parse.quote(q + " when:3d") + "&hl=ko&gl=KR&ceid=KR:ko"
    ok = False
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"})
            raw = urllib.request.urlopen(req, timeout=40).read()
            root = ET.fromstring(raw)
            n = 0
            for it in root.iter("item"):
                t = (it.findtext("title") or "").strip()
                link = (it.findtext("link") or "").strip()
                pub = (it.findtext("pubDate") or "").strip()
                src_el = it.find("source")
                src = (src_el.text or "").strip() if src_el is not None else ""
                try:
                    dt = email.utils.parsedate_to_datetime(pub)
                    kst = dt.astimezone(datetime.timezone(datetime.timedelta(hours=9)))
                    kstr = kst.strftime("%Y-%m-%d %H:%M")
                except Exception:
                    kstr = ""
                key = (t, src)
                if key in seen: continue
                seen.add(key)
                items.append({"query": q, "title": t, "source": src, "link": link, "kst": kstr})
                n += 1
            print(f"[{i+1}/{len(QUERIES)}] {q}: +{n} (total {len(items)})", flush=True)
            ok = True
            break
        except Exception as e:
            print(f"[{i+1}] {q} 실패({attempt+1}): {e}", flush=True)
            time.sleep(12)
    if not ok:
        print(f"[{i+1}] {q} 최종 실패", flush=True)
    json.dump(items, open(OUT, "w"), ensure_ascii=False, indent=1)  # 증분 저장(용량·중단 대비)
    time.sleep(9)

json.dump(items, open(OUT, "w"), ensure_ascii=False, indent=1)
print("saved", OUT, len(items))
