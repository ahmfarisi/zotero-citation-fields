#!/usr/bin/env python3
"""Convert plain-text numbered citations and a numbered reference list in a .docx into Zotero fields.

Usage:
  python3 zotero_fieldify.py manuscript.docx refs.json output.docx [--style URL] [--cite bracket|paren]
                             [--heading REGEX] [--locale en-US] [--auto-abbrev] [--keep-track]

refs.json: {"user_id": "<library ID>", "refs": {"1": {"key": "<Zotero item key>", "csl": {...}}, ...}}
           (group library: "group_id" instead of "user_id")
Requires Python 3 and lxml (pip install lxml).
Part of https://github.com/ahmfarisi/zotero-citation-fields (MIT License)."""
import sys, re, json, zipfile, random, string, copy, argparse
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS = {'w': W}
q = lambda t: '{%s}%s' % (W, t)

ap = argparse.ArgumentParser(description='Convert plain-text numbered citations in a .docx into Zotero fields.')
ap.add_argument('src', help='input .docx with plain-text citations'); ap.add_argument('refs', help='refs.json mapping reference numbers to Zotero items'); ap.add_argument('out', help='output .docx')
ap.add_argument('--style', default='http://www.zotero.org/styles/ieee', help='CSL style ID (default: IEEE)')
ap.add_argument('--cite', choices=['bracket', 'paren'], default='bracket', help='[1] (IEEE, default) or (1) (Vancouver/NLM)')
ap.add_argument('--heading', help='regex for the reference-list heading, matched against the upper-cased paragraph text')
ap.add_argument('--locale', default='en-US', help='CSL locale stored in the document preferences (default: en-US)')
ap.add_argument('--auto-abbrev', action='store_true', help="turn on Zotero's automatic (MEDLINE) journal abbreviations; off by default")
ap.add_argument('--keep-track', action='store_true', help='leave Track Changes on in settings.xml')
a = ap.parse_args()
R = json.load(open(a.refs, encoding='utf-8'))
base = f"http://zotero.org/groups/{R['group_id']}" if R.get('group_id') else f"http://zotero.org/users/{R['user_id']}"
REFS = {int(k): v for k, v in R['refs'].items()}
for i, (n, v) in enumerate(sorted(REFS.items())):
    v['csl'] = dict(v['csl']); v['csl']['id'] = 1000 + i
rid = lambda n=8: ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(n))

z = zipfile.ZipFile(a.src)
files = {n: z.read(n) for n in z.namelist()}
doc = etree.fromstring(files['word/document.xml'])
body = doc.find('w:body', NS)
paras = body.findall('.//w:p', NS)
def ptext(p): return ''.join((e.text or '') if e.tag == q('t') else '\t' for e in p.iter(q('t'), q('tab')))

HEAD = re.compile(a.heading) if a.heading else re.compile(
    r'^(?:[A-Z0-9]{1,3}[.)]\s*)?(REFERENCES|REFERENCE LIST|BIBLIOGRAPHY|LITERATURE CITED|WORKS CITED|DAFTAR PUSTAKA|REFERENSI|DAFTAR REFERENSI|RUJUKAN)$')
head_i = next((i for i, p in enumerate(paras) if HEAD.match(ptext(p).strip().upper())), None)
if head_i is None: sys.exit('Reference-list heading not found (use --heading for a custom heading)')
NUM = re.compile(r'\s*(?:\[(\d+)\]|(\d+)\.)\s')
num = lambda p: (lambda m: int(m.group(1) or m.group(2)) if m else None)(NUM.match(ptext(p)))
bib = [p for p in paras[head_i + 1:] if num(p)]
if not bib: sys.exit('No numbered reference list ([n] or n.) found under the heading')
missing = [num(p) for p in bib if num(p) not in REFS]
if missing: sys.exit(f'Reference numbers missing from refs.json: {missing}')

def run(rpr, kind, text=None):
    r = etree.Element(q('r'))
    if rpr is not None: r.append(copy.deepcopy(rpr))
    if kind in ('begin', 'separate', 'end'):
        fc = etree.SubElement(r, q('fldChar')); fc.set(q('fldCharType'), kind)
    elif kind == 'instr':
        it = etree.SubElement(r, q('instrText')); it.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve'); it.text = text
    else:
        t = etree.SubElement(r, q('t')); t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve'); t.text = text
    return r

if a.cite == 'bracket':
    CIT = re.compile(r'\[\d+\](?:\s*(?:,|–|-|—)\s*\[\d+\])*|\[\d+(?:\s*[,–-]\s*\d+)+\]')
else:
    CIT = re.compile(r'\((\d+(?:\s*[,–-]\s*\d+)*)\)')
def expand(s):
    out = []
    for part in re.split(r'\s*,\s*', s.strip('[]()')):
        part = part.strip('[]')
        m = re.match(r'\[?(\d+)\]?\s*[–—-]\s*\[?(\d+)\]?$', part)
        out += list(range(int(m.group(1)), int(m.group(2)) + 1)) if m else [int(x) for x in re.findall(r'\d+', part)]
    return out

def field(rpr, disp, nums):
    cit = {"citationID": rid(), "properties": {"formattedCitation": disp, "plainCitation": disp, "noteIndex": 0},
           "citationItems": [{"id": REFS[n]['csl']['id'], "uris": [f"{base}/items/{REFS[n]['key']}"], "itemData": REFS[n]['csl']} for n in nums],
           "schema": "https://github.com/citation-style-language/schema/raw/master/csl-citation.json"}
    return [run(rpr, 'begin'), run(rpr, 'instr', ' ADDIN ZOTERO_ITEM CSL_CITATION ' + json.dumps(cit, ensure_ascii=False) + ' '),
            run(rpr, 'separate'), run(rpr, 't', disp), run(rpr, 'end')]

count = 0; contexts = []
for p in paras[:head_i]:
    if p.find('.//w:instrText', NS) is not None: continue
    runs = [r for r in p if r.tag == q('r') and r.find('w:t', NS) is not None and r.find('w:t', NS).text]
    full = ''.join(r.find('w:t', NS).text for r in runs)
    spans = [m for m in CIT.finditer(full) if all(n in REFS for n in expand(m.group(0)))]
    if a.cite == 'paren':  # "(1)" at the start of a paragraph is usually list numbering, not a citation
        spans = [m for m in spans if full[:m.start()].strip()]
    if not spans: continue
    contexts += [full[max(0, m.start() - 35):m.end()] for m in spans]
    c = 0
    for r in runs:
        t = r.find('w:t', NS).text; a0, b0 = c, c + len(t); c = b0
        rpr = r.find('w:rPr', NS); new = []; cur = a0
        for m in spans:
            s0, e0 = m.start(), m.end()
            if e0 <= a0 or s0 >= b0: continue
            if s0 > cur: new.append(run(rpr, 't', full[cur:s0]))
            if a0 <= s0 < b0: new += field(rpr, m.group(0), expand(m.group(0))); count += 1
            cur = max(cur, min(e0, b0))
        if not new: continue
        if cur < b0: new.append(run(rpr, 't', full[cur:b0]))
        parent = r.getparent(); idx = parent.index(r); parent.remove(r)
        for k, nr in enumerate(new): parent.insert(idx + k, nr)

# Bibliography field: keep it inside the editable region of a protected template (permStart/permEnd)
SKIP_START = (q('permStart'), q('bookmarkStart'), q('proofErr'))
rpr0 = next((r.find('w:rPr', NS) for r in bib[0].findall('w:r', NS) if r.find('w:rPr', NS) is not None), None)
ppr = bib[0].find('w:pPr', NS); ins_at = (bib[0].index(ppr) + 1) if ppr is not None else 0
while ins_at < len(bib[0]) and bib[0][ins_at].tag in SKIP_START: ins_at += 1
for k, r in enumerate([run(rpr0, 'begin'), run(rpr0, 'instr', ' ADDIN ZOTERO_BIBL {"uncited":[],"omitted":[],"custom":[]} CSL_BIBLIOGRAPHY '), run(rpr0, 'separate')]):
    bib[0].insert(ins_at + k, r)
end_at = len(bib[-1])
while end_at > 0 and bib[-1][end_at - 1].tag in (q('permEnd'), q('bookmarkEnd')): end_at -= 1
bib[-1].insert(end_at, run(rpr0, 'end'))

# "Bibliography" paragraph style: Zotero applies it at Refresh (bibliographyStyleHasBeenSet=1 means Zotero leaves it as is)
st = etree.fromstring(files['word/styles.xml'])
if st.find('w:style[@w:styleId="Bibliography"]', NS) is None:
    s = etree.SubElement(st, q('style')); s.set(q('type'), 'paragraph'); s.set(q('styleId'), 'Bibliography')
    for tag, val in (('name', 'Bibliography'), ('basedOn', 'Normal'), ('uiPriority', '37')):
        e = etree.SubElement(s, q(tag)); e.set(q('val'), val)
    if ppr is not None:
        sp = etree.SubElement(s, q('pPr'))
        for tag in ('tabs', 'spacing', 'ind', 'jc'):
            e = ppr.find('w:' + tag, NS)
            if e is not None: sp.append(copy.deepcopy(e))
    if rpr0 is not None:
        sr = etree.SubElement(s, q('rPr'))
        for tag in ('rFonts', 'sz', 'szCs'):
            e = rpr0.find('w:' + tag, NS)
            if e is not None: sr.append(copy.deepcopy(e))
    files['word/styles.xml'] = etree.tostring(st, xml_declaration=True, encoding='UTF-8', standalone=True)
for p in bib:
    pp = p.find('w:pPr', NS)
    if pp is None: pp = etree.Element(q('pPr')); p.insert(0, pp)
    if pp.find('w:pStyle', NS) is None:
        ps = etree.Element(q('pStyle')); ps.set(q('val'), 'Bibliography'); pp.insert(0, ps)
files['word/document.xml'] = etree.tostring(doc, xml_declaration=True, encoding='UTF-8', standalone=True)

# With Track Changes on, the Zotero Refresh would be recorded as revisions
tracked = b'trackRevisions' in files['word/settings.xml']
if tracked and not a.keep_track:
    files['word/settings.xml'] = re.sub(rb'<w:trackRevisions\b[^>]*/>', b'', files['word/settings.xml'])

prefs = '<pref name="fieldType" value="Field"/>' + ('<pref name="automaticJournalAbbreviations" value="true"/>' if a.auto_abbrev else '')
pref = (f'<data data-version="3" zotero-version="7.0"><session id="{rid()}"/><style id="{a.style}" locale="{a.locale}" hasBibliography="1" bibliographyStyleHasBeenSet="1"/>'
        f'<prefs>{prefs}</prefs></data>')
CP = 'http://schemas.openxmlformats.org/officeDocument/2006/custom-properties'
VT = 'http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes'
if 'docProps/custom.xml' in files:
    cx = etree.fromstring(files['docProps/custom.xml'])
else:
    cx = etree.Element('{%s}Properties' % CP, nsmap={None: CP, 'vt': VT})
    files['[Content_Types].xml'] = files['[Content_Types].xml'].decode().replace('</Types>', '<Override PartName="/docProps/custom.xml" ContentType="application/vnd.openxmlformats-officedocument.custom-properties+xml"/></Types>').encode()
    files['_rels/.rels'] = files['_rels/.rels'].decode().replace('</Relationships>', '<Relationship Id="rIdZoteroCustom" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/custom-properties" Target="docProps/custom.xml"/></Relationships>').encode()
for pr in cx.findall('{%s}property' % CP):
    if pr.get('name', '').startswith('ZOTERO_PREF_'): cx.remove(pr)
pid = max([int(pr.get('pid')) for pr in cx.findall('{%s}property' % CP)] + [1])
for i in range(0, len(pref), 240):
    pid += 1
    pr = etree.SubElement(cx, '{%s}property' % CP); pr.set('fmtid', '{D5CDD505-2E9C-101B-9397-08002B2CF9AE}'); pr.set('pid', str(pid)); pr.set('name', f'ZOTERO_PREF_{i // 240 + 1}')
    etree.SubElement(pr, '{%s}lpwstr' % VT).text = pref[i:i + 240]
files['docProps/custom.xml'] = etree.tostring(cx, xml_declaration=True, encoding='UTF-8', standalone=True)

with zipfile.ZipFile(a.out, 'w', zipfile.ZIP_DEFLATED) as zo:
    zo.writestr('[Content_Types].xml', files.pop('[Content_Types].xml'))
    for n, b in files.items(): zo.writestr(n, b)
print(f'Citations converted to fields: {count}; references in bibliography: {len(bib)}; saved: {a.out}')
if tracked: print('Track Changes ' + ('LEFT ON (--keep-track)' if a.keep_track else 'turned off in settings.xml'))
if a.cite == 'paren': print('Check each citation context (make sure none is list numbering):'); [print('  ...' + c) for c in contexts]
