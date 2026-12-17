import sys, zipfile, re, xml.etree.ElementTree as ET
z = zipfile.ZipFile(sys.argv[1])
names = [n for n in z.namelist() if re.match(r'Contents/section\d+\.xml', n)]
names.sort(key=lambda n: int(re.search(r'section(\d+)', n).group(1)))
out = []
for n in names:
    root = ET.fromstring(z.read(n))
    for el in root.iter():
        tag = el.tag.split('}')[-1]
        if tag == 't':
            out.append(el.text or '')
        elif tag == 'p':
            out.append('\n')
        elif tag in ('tr',):
            out.append('\n')
        elif tag in ('tc',):
            out.append('\t')
txt = ''.join(out)
txt = re.sub(r'\n{3,}', '\n\n', txt)
sys.stdout.write(txt)
