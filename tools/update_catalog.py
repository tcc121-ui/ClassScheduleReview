"""Refresh the catalog inside index.html each year.

Usage (needs pandoc):  python tools/update_catalog.py "2027-2028 College Catalog.docx" 2027-2028
"""
import re,json,sys,subprocess,pathlib
raw=subprocess.run(['pandoc',sys.argv[1],'-t','plain','--wrap=none'],capture_output=True,check=True).stdout.decode('utf-8')
L=[l.replace('\xa0',' ').rstrip() for l in raw.split('\n')]
SUP='⁰¹²³⁴⁵⁶⁷⁸⁹'
clean=lambda s:re.sub(f'[{SUP}]|\\^\\(?\\d+\\)?','',s).replace('\xa0',' ').strip()
CODE=re.compile(r'\b([A-Z]{3})\s?(\d{2,3})\b')
codes=lambda s:[f'{a} {b}' for a,b in CODE.findall(s) if a not in('GPA',)]
# course descriptions
desc={};cur=None
for i,l in enumerate(L):
    m=re.match(r'^([A-Z]{3}) (\d{2,3}) [-–] (.+)$',l.strip())
    if m and any(x.startswith('Credits:') for x in L[i+1:i+5]):
        cur=f'{m[1]} {m[2]}';desc[cur]={'t':m[3].strip(),'pre':''}
    elif cur and l.startswith('Prerequisite') and not desc[cur]['pre']:
        desc[cur]['pre']=l.split(':',1)[-1].strip()
starts=[i for i,l in enumerate(L) if re.match(r'^\*?Program Code\b',l.strip())]
def title_at(i):
    j=i-1
    while not L[j].strip(): j-=1
    return j,clean(L[j])
progs=[]
for n,i in enumerate(starts):
    j,name=title_at(i)
    end=title_at(starts[n+1])[0] if n+1<len(starts) else len(L)
    code=re.sub(r'.*Program Code:?','',L[i]).strip(' :*')
    sems=[];sem=None;last=0
    for l in L[i+1:end]:
        s=clean(l)
        if not s: continue
        m=re.match(r'^(?:Semester )?(Pre-Admission Semester)$|^Semester (\d)$',s)
        if m:
            k=0 if m[1] else int(m[2])
            if k and k<=last: break   # a second track or a following section
            sem={'n':k,'c':[],'e':0};sems.append(sem);last=k;continue
        if re.match(r'^(Semester Total|Program Total|Total |Program Footnotes|Footnotes)',s): sem=None;continue
        if sem is None: continue
        body=re.sub(r'^[-•]\s+','',s)
        if body.startswith('_') or re.search(r'\bElective\b',body) and not CODE.match(body): sem['e']+=1;continue
        if re.match(r'^(or|OR)\b',body) and sem['c']:
            sem['c'][-1]['o']+=[c for c in codes(body) if c not in sem['c'][-1]['o']];continue
        if not CODE.match(body): continue
        o=[]
        for c in codes(body):
            if c not in o:o.append(c)
        if len(o)>1 and not re.search(r'\bor\b|/',body,re.I):
            for c in o: sem['c'].append({'o':[c]})
        else: sem['c'].append({'o':o})
    progs.append({'name':name,'code':code,'sems':[s for s in sems if s['c'] or s['e']]})
need={c for p in progs for s in p['sems'] for x in s['c'] for c in x['o']}
data=json.dumps({'year':sys.argv[2],'programs':progs,'courses':{c:desc[c] for c in need if c in desc},'nodesc':sorted(need-set(desc))},separators=(',',':')).replace('<','\\u003c')
page=pathlib.Path(__file__).resolve().parent.parent/'index.html'
html,n=re.subn(r'(<script type="application/json" id="catalog">).*?(</script>)',lambda m:m[1]+data+m[2],page.read_text(encoding='utf-8'),count=1,flags=re.S)
assert n==1,'catalog block not found'
page.write_text(html,encoding='utf-8')
print('programs',len(progs),'with a semester plan',sum(bool(p['sems']) for p in progs),'courses without description',sorted(need-set(desc)))
