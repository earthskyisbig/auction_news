import re, sys, json
txt = open(sys.argv[1]).read()
start = txt.rindex("붙임 2")
end = txt.rindex("붙임 3")
seg = txt[start:end]
# 셀 토큰화
cells = [c.strip() for c in re.split(r'[\t\n]+', seg)]
cells = [c for c in cells if c != ""]
rows = []
i = 0
num = re.compile(r'^-?\d+\.\d+$')
while i < len(cells):
    name = cells[i]
    vals = []
    j = i+1
    while j < len(cells) and num.match(cells[j]):
        vals.append(float(cells[j])); j += 1
    if len(vals) == 8 and not num.match(name):
        rows.append([name.replace(" ","")] + vals)
        i = j
    else:
        i += 1
# 매매 / 전세 구분: '서울' 또는 '도심권'이 두 번 나오는 지점
idx = [k for k,r in enumerate(rows) if r[0] in ("도심권",)]
print("도심권 위치:", idx)
out = {"header": ["지역","25누계","26누계","11.9","11.16","11.23","11.30","12.7","12.14"]}
if len(idx) >= 2:
    out["매매"] = rows[idx[0]:idx[1]]
    out["전세"] = rows[idx[1]:]
else:
    out["all"] = rows
json.dump(out, open(sys.argv[2],"w"), ensure_ascii=False, indent=1)
for k in ("매매","전세"):
    if k in out:
        print(f"=== {k} ({len(out[k])}행) ===")
        for r in out[k]:
            print(f"{r[0]:<8} 25누계 {r[1]:>7.2f}  26누계 {r[2]:>7.2f}  11.30 {r[6]:>6.2f}  12.7 {r[7]:>6.2f}  12.14 {r[8]:>6.2f}")
