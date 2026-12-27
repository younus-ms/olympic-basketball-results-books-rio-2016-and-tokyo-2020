import pymupdf, re, json, sys
from collections import defaultdict

BOOKS = {'rio2016': {'pdf':'raw/rio2016.pdf','label':'Rio 2016'},
         'tokyo2020': {'pdf':'raw/tokyo2020.pdf','label':'Tokyo 2020'}}

def rows_of(page, tol=1.6):
    rows=defaultdict(list)
    for w in page.get_text('words'):
        x0,y0,x1,y1,txt = w[0],w[1],w[2],w[3],w[4]
        key=None
        for k in rows:
            if abs(k-y0)<=tol: key=k; break
        rows[key if key is not None else y0].append((x0,y0,x1,y1,txt))
    out=[]
    for y in sorted(rows):
        out.append(sorted(rows[y], key=lambda t:t[0]))
    return out

def merge_labels(tokens, gap=2.5):
    """merge adjacent tokens into labels: returns list of (text, x0, x1)"""
    out=[]
    for t in tokens:
        if out and t[0]-out[-1][2] <= gap:
            txt,x0,x1 = out[-1]
            out[-1]=(txt+' '+t[4], x0, t[2])
        else:
            out.append((t[4], t[0], t[2]))
    return out

def header_centers(rows):
    """find the two header lines and return ordered column centers dict"""
    for i,r in enumerate(rows):
        texts=[t[4] for t in r]
        if 'MIN' in texts and 'PTS' in texts and 'Name' in texts:
            line1=[(t[0].replace(' ',''),t[1],t[2]) for t in merge_labels(r, 3.0)]
            # second header line with M/A % OR DR TOT
            line2=None
            for j in range(i+1, min(i+3,len(rows))):
                if any(t[4]=='TOT' for t in rows[j]) and any(t[4]=='OR' for t in rows[j]):
                    line2=[]
                    for t in merge_labels(rows[j], 3.0):
                        lab=t[0].replace(' ','')
                        if lab=='DRTOT':
                            line2.append(('DR',t[1],t[1]+10)); line2.append(('TOT',t[1]+10,t[2]))
                        elif lab in ('M/A','%','OR','DR','TOT'):
                            line2.append((lab,t[1],t[2]))
                    break
            if line2 is None: return None
            cols=[]
            for txt,x0,x1 in line1:
                if txt in ('MIN','AS','TO','ST','BS','PF','FD','+/-','PTS'):
                    cols.append((txt,(x0+x1)/2))
            # line2 order: M/A % M/A % M/A % M/A % OR DR TOT
            ma=[c for c in line2 if c[0]=='M/A']
            pc=[c for c in line2 if c[0]=='%']
            names=['FG_MA','FG_PCT','P2_MA','P2_PCT','P3_MA','P3_PCT','FT_MA','FT_PCT']
            idx=0
            for k in range(4):
                cols.append((names[idx], (ma[k][1]+ma[k][2])/2)); idx+=1
                cols.append((names[idx], (pc[k][1]+pc[k][2])/2)); idx+=1
            for txt,x0,x1 in line2:
                if txt in ('OR','DR','TOT'):
                    cols.append((txt,(x0+x1)/2))
            order=['MIN','FG_MA','FG_PCT','P2_MA','P2_PCT','P3_MA','P3_PCT','FT_MA','FT_PCT','OR','DR','TOT','AS','TO','ST','BS','PF','FD','+/-','PTS']
            d={c[0]:c[1] for c in cols}
            if set(order)!=set(d.keys()): return None
            return {k:d[k] for k in order}
    return None

NUMPAT=re.compile(r'^[+-]?\d+(/\d+)?$|^\d+:\d+$')
def assign(tokens, centers, order):
    """assign numeric tokens to nearest column center"""
    out={}
    for x0,y0,x1,y1,txt in tokens:
        if not NUMPAT.match(txt): continue
        if x1 < centers['MIN']-14: continue
        c=(x0+x1)/2
        best=min(order, key=lambda k: abs(centers[k]-c))
        dist=abs(centers[best]-c)
        if dist>14: 
            out.setdefault('_unassigned',[]).append(txt)
            continue
        out[best]=txt
    return out

def num(s):
    if s is None: return None
    s=s.replace(',','')
    try: return int(s)
    except: 
        try: return float(s)
        except: return None

def parse_ma(s):
    if not s or '/' not in s: return None,None
    a,b=s.split('/',1)
    return num(a), num(b)

def parse_game(page, book):
    rows=rows_of(page)
    text=page.get_text()
    if 'Scoring by 5 min intervals' not in text: return None
    gender=None
    head=' '.join(text.split('\n')[:30])
    if 'Women' in head or 'Feminino' in head or '女子' in head: gender='W'
    elif 'Men' in head or 'Masculino' in head or '男子' in head: gender='M'
    g={"book":book,"page":page.number+1,"gender":gender}
    # game number
    m=re.search(r'\bGame\s+(\d+)\b', text)
    g['game_no']=int(m.group(1)) if m else None
    # score line
    for r in rows:
        txts=[t[4] for t in r]
        if 'vs' in txts:
            i=txts.index('vs')
            if i>=2 and i+1<len(txts):
                g['team1']=txts[i-2]; g['score1']=num(txts[i-1]); g['score2']=num(txts[i+1]); g['team2']=txts[i+2] if i+2<len(txts) else None
            break
    # quarters
    for r in rows:
        line=' '.join(t[4] for t in r)
        if re.match(r'^\(\d+-\d+', line):
            qs=re.findall(r'(\d+)\s*-\s*(\d+)', line)
            g['quarters']=[[int(a),int(b)] for a,b in qs]
            break
    # 5-min splits
    for i,r in enumerate(rows):
        line=' '.join(t[4] for t in r)
        if line.startswith('Scoring by 5 min'):
            g['splits']={}
            need=8+max(0,len(g.get('quarters',[]))-4)
            def tail(rr):
                nums=[num(t[4]) for t in rr if num(t[4]) is not None]
                return nums[-need:] if len(nums)>=need else None
            a=tail(r)
            if a: g['splits'][g.get('team1')]=a
            if i+1<len(rows):
                r2=rows[i+1]
                if r2 and r2[0][4]==g.get('team2'):
                    b=tail(r2)
                    if b: g['splits'][g.get('team2')]=b
            break
    # meta lines
    for r in rows:
        line=' '.join(t[4] for t in r)
        if re.search(r'\b(Start Time|Attendance|Game Duration|Referee|Crew Chief|Commissioner|Umpires)\b', line):
            g.setdefault('meta_lines',[]).append(line)
    # date
    for r in rows[:14]:
        line=' '.join(t[4] for t in r)
        m=re.match(r'^(MON|TUE|WED|THU|FRI|SAT|SUN) (\d{1,2}) (JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC) (\d{4})', line)
        if m: g['date']=f"{m.group(4)}-{m.group(3)}-{m.group(2).zfill(2)}"; g['date_raw']=line; break
    # venue
    for r in rows[:3]:
        line=' '.join(t[4] for t in r)
        if line and not line.startswith('Basketball'):
            g.setdefault('venue',line.split('  ')[0].strip()); break
    # phase: line containing Round/Group/Final etc in top
    for r in rows[:12]:
        line=' '.join(t[4] for t in r)
        if re.search(r'(Preliminary Round|Quarterfinal|Semifinal|Bronze Medal Game|Gold Medal Game|Classification|Placement)', line):
            g['phase']=line.strip(); break
    # team names full
    g['team_names']={}
    for r in rows:
        line=' '.join(t[4] for t in r)
        m=re.match(r'^([A-Z]{3}) - (.+)$', line)
        if m: g['team_names'][m.group(1)]=m.group(2).strip()
    # team stat table
    stat_labels=['Points from Turnovers','Points in the Paint','Second Chance Points','Fast Break Points','Bench Points','Biggest Lead','Biggest Scoring Run','Lead Changes','Times Tied','Time Leading']
    for i,r in enumerate(rows):
        line=' '.join(t[4] for t in r)
        if line.startswith('Points from Turnovers'):
            g['team_stats']={}
            for r2 in rows[i:i+10]:
                txts=[t[4] for t in r2]
                joined=' '.join(txts)
                for lab in stat_labels:
                    if joined.startswith(lab):
                        rest=[t for t in r2 if t[0] > 140]
                        g['team_stats'].setdefault(lab,[' '.join(t[4] for t in rest)])
            break
    # player tables
    centers=header_centers(rows)
    g['centers']=centers
    order=['MIN','FG_MA','FG_PCT','P2_MA','P2_PCT','P3_MA','P3_PCT','FT_MA','FT_PCT','OR','DR','TOT','AS','TO','ST','BS','PF','FD','+/-','PTS']
    players=[]
    totals=[]
    blocks=[]
    cur=None
    for r in rows:
        txts=[t[4] for t in r]
        joined=' '.join(txts)
        # team block header e.g. 'TUR - Turkey'
        if len(txts)>=2 and re.match(r'^[A-Z]{3}$',txts[0]) and '-' in txts:
            if txts[0] in (g.get('team1'),g.get('team2')):
                cur={'team':txts[0],'rows':[]}
                blocks.append(cur)
                continue
        if cur is None: continue
        if txts and (txts[0].startswith('Totals')):
            a=assign(r[1:], centers, order) if centers else {}
            a['_raw']=joined
            cur['totals']=a
            continue
        if txts and txts[0].startswith('Team') and 'Coach' in joined:
            a=assign([t for t in r if t[0]>250], centers, order) if centers else {}
            a['_raw']=joined
            cur['team_rebounds']=a
            continue
        if txts and re.match(r'^\*?\d{1,2}$', txts[0]) and t_x_ok(r):
            a=assign(r, centers, order) if centers else {}
            name=' '.join(t[4] for t in r if (t[0]>30 and (not centers or t[2] < centers['MIN']-9) and not re.match(r'^\*?\d{1,2}$',t[4]))).strip()
            a['_name']=name; a['_raw']=joined
            a['_starter']=txts[0].startswith('*')
            a['_no']=int(txts[0].lstrip('*'))
            cur['rows'].append(a)
    for b in blocks:
        for r in b['rows']+[b.get('totals',{})]:
            for k in ('FG_MA','P2_MA','P3_MA','FT_MA'):
                if k in r:
                    mk,at=parse_ma(r[k]); r[k+'_M']=mk; r[k+'_A']=at
    g['blocks']=blocks
    return g

def t_x_ok(r):
    return True

def main():
    from collections import Counter
    out=[]
    for book,cfg in BOOKS.items():
        doc=pymupdf.open(cfg['pdf'])
        for p in doc:
            g=parse_game(p, book)
            if g: out.append(g)
        print(book,'pages',len(doc),file=sys.stderr)
    json.dump(out, open('build/games_raw.json','w'), ensure_ascii=False, indent=1)
    print('games parsed', len(out))
    print(Counter((g['book'],g['gender']) for g in out))
    print('missing centers', [(g['book'],g['page']) for g in out if not g.get('centers')])
    print('blocks != 2', [(g['book'],g['page'],len(g['blocks'])) for g in out if len(g['blocks'])!=2])

if __name__=='__main__':
    main()
