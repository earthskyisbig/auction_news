import re, sys, json
txt = open(sys.argv[1]).read()
start = txt.rindex("붙임 2")
end = txt.rindex("붙임 3")
seg = txt[start:end]
cells = [c.strip() for c in re.split(r'[\t\n]+', seg)]
cells = [c for c in cells if c != ""]
num = re.compile(r'^-?\d+\.\d+$')

# --- 헤더 동적 추출: '‘25년'/'’25년' 뒤로 오는 날짜 라벨(M.D)을 순서대로 읽는다 ---
datelab = re.compile(r'^\d{1,2}\.\d{1,2}$')
# 헤더 영역 = 첫 지역명('서울') 등장 전까지
stop = next((k for k, c in enumerate(cells) if c == "서울"), 40)
hdr_dates = []
for c in cells[:stop]:
    if datelab.match(c) and c not in hdr_dates:
        hdr_dates.append(c)
header = ["지역", "25누계", "26누계"] + hdr_dates

rows = []
i = 0
ncol = len(header) - 1
while i < len(cells):
    name = cells[i]
    vals = []
    j = i + 1
    while j < len(cells) and num.match(cells[j]):
        vals.append(float(cells[j])); j += 1
    if len(vals) == ncol and not num.match(name):
        rows.append([name.replace(" ", "")] + vals)
        i = j
    else:
        i += 1

idx = [k for k, r in enumerate(rows) if r[0] in ("도심권",)]
out = {"header": header, "ncol": ncol, "도심권위치": idx}
if len(idx) >= 2:
    out["매매"] = rows[idx[0]:idx[1]]
    out["전세"] = rows[idx[1]:]
else:
    out["전체"] = rows
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
print("header:", header)
print("매매", len(out.get("매매", [])), "전세", len(out.get("전세", [])), "전체", len(out.get("전체", [])))
