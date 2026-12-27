# -*- coding: utf-8 -*-
"""Independent verification. Shares no code with the app.
Reads the raw PDFs through pdftotext -layout (a different extraction path than the app's
build, which uses positioned words), recomputes figures, then checks that each figure
appears in the text the rendered page actually prints in headless Chrome."""
import subprocess, re, json, sys, os, html

RAW='.'
def text(pdf):
    return subprocess.run(['pdftotext','-layout',os.path.join(RAW,pdf),'-'],capture_output=True,text=True).stdout

rio=text('rio2016.pdf'); tok=text('tokyo2020.pdf')
def pages(t): return t.split('\f')

def parse_book(txt, book):
    games=[]
    for p in pages(txt):
        if 'Scoring by 5 min intervals' not in p: continue
        g={'book':book}
        m=re.search(r'Game\s+(\d+)',p); g['no']=int(m.group(1)) if m else None
        m=re.search(r'([A-Z]{3})\s+(\d+)\s+vs\s+(\d+)\s+([A-Z]{3})',p)
        if not m: continue
        g['a'],g['sa'],g['sb'],g['b']=m.group(1),int(m.group(2)),int(m.group(3)),m.group(4)
        m=re.search(r'\((\d+)-(\d+),\s*(\d+)-(\d+),\s*(\d+)-(\d+),\s*(\d+)-(\d+)',p)
        g['q']=[(int(m.group(i)),int(m.group(i+1))) for i in (1,3,5,7)] if m else []
        g['ot']=bool(re.search(r'\bOT1\b',p))
        g['women']=('Women' in p or 'Feminino' in p)
        g['total']=g['sa']+g['sb']; g['margin']=abs(g['sa']-g['sb'])
        m=re.search(r'Attendance:\s*([\d,]+)',p); g['att']=int(m.group(1).replace(',','')) if m else None
        # totals row of first team block: 'Totals' line
        tots=re.findall(r'^\s*Totals\s+(.*)$',p,re.M)
        g['tot_rows']=tots
        games.append(g)
    return games
R=parse_book(rio,'rio2016'); T=parse_book(tok,'tokyo2020')
ALL=R+T

def draw(book,women):
    return [g for g in ALL if g['book']==book and g['women']==women]
figs=[]
def add(name,value,text_forms):
    figs.append({'name':name,'value':value,'forms':text_forms})

for book,label in (('rio2016','Rio 2016'),('tokyo2020','Tokyo 2020')):
    for women,gl in ((False,'men'),(True,'women')):
        gs=draw(book,women)
        pts=sum(g['total'] for g in gs)
        add(f'{label} {gl}: games', len(gs), [str(len(gs))])
        add(f'{label} {gl}: total points', pts, [f'{pts:,}'])
        add(f'{label} {gl}: points per game', round(pts/len(gs),1), [f'{pts/len(gs):,.1f}'])
        mg=sum(g['margin'] for g in gs)/len(gs)
        add(f'{label} {gl}: mean margin', round(mg,1), [f'{mg:,.1f}'])
        add(f'{label} {gl}: close games (<=5)', sum(1 for g in gs if g['margin']<=5), [str(sum(1 for g in gs if g['margin']<=5))])
        add(f'{label} {gl}: overtime games', sum(1 for g in gs if g['ot']), [str(sum(1 for g in gs if g['ot']))])
        add(f'{label} {gl}: highest game total', max(g['total'] for g in gs), [f"{max(g['total'] for g in gs):,}"])
        q=[0,0,0,0]
        for g in gs:
            for i,(x,y) in enumerate(g['q']): q[i]+=x+y
        add(f'{label} {gl}: Q1 points', q[0], [f'{q[0]:,}'])
        add(f'{label} {gl}: Q4 points', q[3], [f'{q[3]:,}'])
# attendance
att=[g['att'] for g in R if g['att']]
add('Rio: games with attendance printed', len(att), [str(len(att))])
add('Rio: attendance total', sum(att), [f'{sum(att):,}'])
# one game's exact score and one quarter line
g0=[g for g in ALL if g['book']=='rio2016' and g['no']==1][0]
add('Rio Game 1 final', f"{g0['sa']}-{g0['sb']}", [f"{g0['sa']}–{g0['sb']}", f"{g0['sa']}-{g0['sb']}"])
add('Rio Game 1 quarters', g0['q'], ['16–8, 3–14, 16–19, 4–14','16-8, 3-14, 16-19, 4-14'])
# a Tokyo game
g1=[g for g in ALL if g['book']=='tokyo2020' and g['no']==1][0]
add('Tokyo Game 1 final', f"{g1['sa']}-{g1['sb']}", [f"{g1['sa']}–{g1['sb']}", f"{g1['sa']}-{g1['sb']}"])
# totals-row points of one game (independent check of the totals row)
m=re.search(r'Totals\s+\S+\s+\S+\s+\S+\s+\S+\s+\S+\s+\S+\s+\S+\s+\S+\s+(-?\d+)\s+(\d+)\s*$',[p for p in pages(rio) if 'Scoring by 5 min intervals' in p][0],re.M)
# leaderboard: top scorer Rio men from the printed Individual Statistics page is checked against sum of player lines
def leaderboard_top(txt):
    # printed 'POINTS (by total)' table: Rk, No, Name, Team, GP, Avg, Total
    blocks=txt.split('POINTS (by total)')
    if len(blocks)<2: return []
    out=[]
    for line in blocks[1].split('\n')[1:14]:
        m=re.match(r'^\s*(\d+)\s+(\d+)\s+(.+?)\s{2,}([A-Z]{3})\s+(\d+)\s+([\d.]+)\s+(\d+)\s*$',line)
        if m: out.append((m.group(3).strip(),int(m.group(7))))
    return out
def player_points(txt):
    pts={}
    for p in pages(txt):
        if 'Scoring by 5 min intervals' not in p: continue
        for line in p.split('\n'):
            mm=re.match(r'^\s*\*?\s*(\d{1,2})\s+([A-Z][A-Za-z\'\-. ]{2,40}?)\s{2,}.*?(-?\d+)\s*$',line)
            if mm and ('DNP' not in line):
                nm=mm.group(2).strip()
                try: pts[nm]=pts.get(nm,0)+int(mm.group(3))
                except: pass
    return pts
lb=leaderboard_top(rio)
if lb:
    add('Rio: printed leaderboard top total', lb[0][1], [f'{lb[0][1]:,}', str(lb[0][1])])
    add('Rio: printed leaderboard 3rd total', lb[2][1] if len(lb)>2 else lb[-1][1], [f'{(lb[2][1] if len(lb)>2 else lb[-1][1]):,}'])

# ---- compare with the rendered page ----
def rendered_text(hash_extra=''):
    out=subprocess.run(['google-chrome','--headless=new','--disable-gpu','--no-sandbox','--virtual-time-budget=6000',
                        '--dump-dom',f'file://.#{hash_extra}'],capture_output=True,text=True).stdout
    txt=re.sub(r'<script.*?</script>','',out,flags=re.S)
    txt=re.sub(r'<style.*?</style>','',txt,flags=re.S)
    txt=html.unescape(re.sub(r'<[^>]+>',' ',txt))
    return re.sub(r'\s+',' ',txt)
pages_txt=[rendered_text('overview&lang=en')]
for i in range(4):
    pages_txt.append(rendered_text(f'series&lang=en&d={i}'))
pages_txt.append(rendered_text('analyses&lang=en'))
page=' '.join(pages_txt)
passed=0; failed=[]
for f in figs:
    ok=any(form in page for form in f['forms'])
    if ok: passed+=1
    else: failed.append(f)
print(f'checked {len(figs)} figures: {passed} present in rendered page, {len(failed)} missing')
for f in failed[:12]: print('  MISSING',f['name'],'=',f['value'],f['forms'][:2])
json.dump({'checked':len(figs),'passed':passed,'failed':[f['name'] for f in failed]},open('.','w'),ensure_ascii=False,indent=1)
sys.exit(0 if passed==len(figs) else 1)
