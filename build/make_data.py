import pymupdf, re, json, sys, datetime
sys.path.insert(0,'build')
from parse_tables import page_rows, parse_rosters, parse_summary, inband

MONTH={'JAN':1,'FEB':2,'MAR':3,'APR':4,'MAY':5,'JUN':6,'JUL':7,'AUG':8,'SEP':9,'OCT':10,'NOV':11,'DEC':12}
BOOKS=[('rio2016','Rio 2016',2016,'raw/rio2016.pdf'),('tokyo2020','Tokyo 2020',2021,'raw/tokyo2020.pdf')]
LABELS=['Points from Turnovers','Points in the Paint','Second Chance Points','Fast Break Points','Bench Points',
        'Biggest Lead','Biggest Scoring Run','Lead Changes','Times Tied','Time Leading']
LABWORDS=set(' '.join(LABELS).split())

LEFT_LABELS=['Points from Turnovers','Points in the Paint','Second Chance Points','Fast Break Points','Bench Points']
RIGHT_LABELS=['Biggest Lead','Biggest Scoring Run','Lead Changes','Times Tied','Time Leading']
def parse_teamstats(p):
    out={}
    for y,r in page_rows(p):
        left=[x for x in r if (x[0]+x[2])/2 < 300]
        right=[x for x in r if (x[0]+x[2])/2 >= 300]
        def labval(toks,labels,lo,hi):
            words=[x[4] for x in toks]
            for lab in labels:
                lw=lab.split()
                if words[:len(lw)]==lw:
                    vals=[x[4] for x in toks if lo<=(x[0]+x[2])/2<=hi]
                    return lab, vals
            return None,None
        lab,vals=labval(left,LEFT_LABELS,130,300)
        if lab: out[lab]=vals
        lab,vals=labval(right,RIGHT_LABELS,410,560)
        if lab: out[lab]=vals
    return out

def to_int(s):
    if s is None: return None
    m=re.search(r'-?\d+', s.replace(',',''))
    return int(m.group()) if m else None

def parse_paint(s):
    m=re.match(r'^(\d+)\s*\((\d+)/(\d+)\)\s*(\d+)%', s or '')
    if not m: return None
    return {'pts':int(m.group(1)),'m':int(m.group(2)),'a':int(m.group(3)),'pct':int(m.group(4))}

def parse_run(s):
    m=re.match(r'^(\d+-\d+)\s*\(([^)]*)\)', s or '')
    if not m: return None
    return {'run':m.group(1),'span':m.group(2)}

def parse_min(s):
    if not s or ':' not in s: return None
    a,b=s.split(':'); 
    try: return int(a)*60+int(b)
    except: return None

def parse_made(s):
    if not s or '/' not in s: return None,None
    a,b=s.split('/')
    try: return int(a),int(b)
    except: return None,None

def clean_name(n):
    cap='(C)' in n
    n=re.sub(r'\s*\(C\)','',n).strip()
    return n,cap

games=[]
problems=[]
for book,label,year,pdf in BOOKS:
    doc=pymupdf.open(pdf)
    n=0
    for p in doc:
        t=p.get_text()
        if 'Scoring by 5 min intervals' not in t: continue
        rows=page_rows(p)
        head=' '.join(t.split('\n')[:30])
        gender='W' if ('Women' in head or 'Feminino' in head or '女子' in head) else 'M'
        # score line
        team1=score1=team2=score2=None
        for y,r in rows:
            txts=[x[4] for x in r]
            if 'vs' in txts:
                i=txts.index('vs'); team1=txts[i-2]; score1=int(txts[i-1]); score2=int(txts[i+1]); team2=txts[i+2]; break
        gno=None
        for y,r in rows:
            txts=[x[4] for x in r]
            if txts[:1]==['Game'] and len(txts)>1 and txts[1].isdigit(): gno=int(txts[1]); break
        # quarters
        quarters=None
        for y,r in rows:
            line=' '.join(x[4] for x in r)
            if re.match(r'^\(\d+-\d+', line):
                quarters=[[int(a),int(b)] for a,b in re.findall(r'(\d+)\s*-\s*(\d+)', line)]; break
        # splits
        splits={}
        for i,(y,r) in enumerate(rows):
            line=' '.join(x[4] for x in r)
            if line.startswith('Scoring by 5 min'):
                need=8+max(0,len(quarters)-4)
                def tail(rr):
                    nums=[]
                    for x in rr:
                        if re.match(r'^\d+$',x[4]) and (x[0]+x[2])/2>170:
                            nums.append(int(x[4]))
                    return nums[-need:] if len(nums)>=need else None
                a=tail(r)
                if a: splits[team1]=a
                if i+1<len(rows) and rows[i+1][1] and rows[i+1][1][0][4]==team2:
                    b=tail(rows[i+1][1])
                    if b: splits[team2]=b
                break
        # date / phase / venue / meta
        date=None; phase=None; venue=None
        for y,r in rows:
            line=' '.join(x[4] for x in r)
            m=re.search(r'\b(MON|TUE|WED|THU|FRI|SAT|SUN) (\d{1,2}) (JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC) (\d{4})\b', line)
            if m and not date:
                date=f"{m.group(4)}-{MONTH[m.group(3)]:02d}-{int(m.group(2)):02d}"
            if phase is None:
                mp=re.search(r'(Preliminary Round Group [A-C]|Preliminary Round|Quarterfinal|Semifinal|Bronze Medal Game|Gold Medal Game|Classification [0-9-]+)', line)
                if mp: phase=mp.group(1)
            if venue is None:
                mv=re.match(r'^(.*?)\s+Basketball$', line)
                if mv and len(mv.group(1))>3 and 'Basketball' not in mv.group(1): venue=mv.group(1)
        attendance=None
        for y,r in rows:
            line=' '.join(x[4] for x in r)
            m=re.search(r'Attendance:\s*([\d,]+)', line)
            if m: attendance=int(m.group(1).replace(',','')); break
        start=None
        for y,r in rows:
            line=' '.join(x[4] for x in r)
            m=re.search(r'Start Time:\s*(\d{1,2}:\d{2})', line)
            if m: start=m.group(1); break
        duration=None
        for y,r in rows:
            line=' '.join(x[4] for x in r)
            m=re.search(r'Game Duration:\s*(\d+:\d+)', line)
            if m: duration=m.group(1); break
        officials={}
        for y,r in rows:
            line=' '.join(x[4] for x in r)
            if line.startswith('Referee:') or line.startswith('Crew Chief:'):
                officials['head']=re.sub(r'^(Referee|Crew Chief):\s*','',line.split('Commissioner')[0]).strip()
                m=re.search(r'Commissioner:\s*(.*)$', line)
                if m: officials['commissioner']=m.group(1).strip()
            elif line.startswith('Umpires:'):
                officials['umpires']=re.sub(r'^Umpires:\s*(Umpires:\s*)?','',line).strip()
        # blocks from words
        centers=None
        from parse_games import header_centers, assign
        rows_only=[r for y,r in rows]
        centers=header_centers(rows_only)
        order=['MIN','FG_MA','FG_PCT','P2_MA','P2_PCT','P3_MA','P3_PCT','FT_MA','FT_PCT','OR','DR','TOT','AS','TO','ST','BS','PF','FD','+/-','PTS']
        blocks=[]; cur=None
        for y,r in rows:
            txts=[x[4] for x in r]
            if len(txts)>=2 and re.match(r'^[A-Z]{3}$',txts[0]) and '-' in txts and txts[0] in (team1,team2):
                cur={'team':txts[0],'rows':[],'totals':{},'team_row':{}}; blocks.append(cur); continue
            if cur is None: continue
            line=' '.join(txts)
            if txts and txts[0].startswith('Totals'):
                cur['totals']=assign(r[1:],centers,order) if centers else {}
                continue
            if txts and txts[0].startswith('Team') and 'Coach' in line:
                cur['team_row']=assign([x for x in r if x[0]>250],centers,order) if centers else {}
                continue
            if txts and re.match(r'^\*?\d{1,2}$',txts[0]):
                a=assign(r,centers,order) if centers else {}
                nm=' '.join(x[4] for x in r if x[0]>30 and x[2]<centers['MIN']-9 and not re.match(r'^\*?\d{1,2}$',x[4]))
                name,cap=clean_name(nm)
                pl={'no':int(txts[0].lstrip('*')),'name':name,'captain':cap,'starter':txts[0].startswith('*')}
                dnp=any(x[4]=='DNP' for x in r)
                pl['dnp']=dnp
                if not dnp:
                    pl['min_s']=parse_min(a.get('MIN'))
                    for k,pre in [('FG_MA','fg'),('P2_MA','p2'),('P3_MA','p3'),('FT_MA','ft')]:
                        mk,at=parse_made(a.get(k)); pl[pre+'_m']=mk; pl[pre+'_a']=at
                    for k,key in [('FG_PCT','fg_pct'),('P2_PCT','p2_pct'),('P3_PCT','p3_pct'),('FT_PCT','ft_pct'),('OR','oreb'),('DR','dreb'),('TOT','reb'),('AS','ast'),('TO','tov'),('ST','stl'),('BS','blk'),('PF','pf'),('FD','fd'),('+/-','pm'),('PTS','pts')]:
                        v=a.get(k)
                        try: pl[key]=int(v) if v is not None else None
                        except: pl[key]=None
                cur['rows'].append(pl)
        # team stats
        ts=parse_teamstats(p)
        def g(lab,n):
            v=ts.get(lab,[])
            if len(v)<2*n: return None
            return [v[i*n:(i+1)*n] for i in range(2)]
        def pair1(lab):
            v=g(lab,1); return [to_int(v[0][0]) if v else None, to_int(v[1][0]) if v else None]
        def pairpaint(lab):
            v=g(lab,3)
            if not v: return [None,None]
            return [parse_paint(' '.join(x)) for x in v]
        def pairrun(lab):
            v=g(lab,2)
            if not v: return [None,None]
            return [parse_run(' '.join(x)) for x in v]
        stats={}
        stats['to_points']=pair1('Points from Turnovers')
        stats['paint']=pairpaint('Points in the Paint')
        stats['second_chance']=pair1('Second Chance Points')
        stats['fast_break']=pair1('Fast Break Points')
        stats['bench']=pair1('Bench Points')
        stats['biggest_lead']=pair1('Biggest Lead')
        stats['biggest_run']=pairrun('Biggest Scoring Run')
        lc=ts.get('Lead Changes',[]); stats['lead_changes']=to_int(lc[0]) if lc else None
        tt=ts.get('Times Tied',[]); stats['times_tied']=to_int(tt[0]) if tt else None
        tl=g('Time Leading',1); stats['time_leading']=[tl[0][0],tl[1][0]] if tl else [None,None]
        gid=f"{'RIO16' if year==2016 else 'TOK20'}-{gender}-{gno:02d}"
        rec={'id':gid,'book':book,'tournament':label,'year':(2016 if year==2016 else 2020),'published':year,'gender':gender,'game_no':gno,'date':date,
             'phase':phase,'group':(re.search(r'Group ([A-C])',phase).group(1) if phase and 'Group' in phase else None),
             'venue':venue,'start':start,'attendance':attendance,'duration':duration,'officials':officials,
             'page':p.number+1,
             'teams':[{'code':team1,'score':score1,'quarters':[q[0] for q in quarters],'splits':splits.get(team1),
                       'totals':{k:v for k,v in blocks[0]['totals'].items() if k!='_unassigned'},'team_row':blocks[0]['team_row'],'players':blocks[0]['rows']},
                      {'code':team2,'score':score2,'quarters':[q[1] for q in quarters],'splits':splits.get(team2),
                       'totals':{k:v for k,v in blocks[1]['totals'].items() if k!='_unassigned'},'team_row':blocks[1]['team_row'],'players':blocks[1]['rows']}],
             'team_names':{},'stats':stats,'n_periods':len(quarters),'quarter_pairs':quarters}
        # team names map filled later from roster/summary
        games.append(rec)
        n+=1
    print(book,'games',n, file=sys.stderr)

# team names from 'XXX - Name' lines anywhere in the book (rosters + game pages)
names={}
for book,label,year,pdf in BOOKS:
    doc=pymupdf.open(pdf)
    for p in doc:
        for y,r in page_rows(p):
            line=' '.join(x[4] for x in r)
            m=re.match(r'^([A-Z]{3}) - ([A-Za-z][^0-9]{2,40})$', line)
            if m and m.group(1) not in names:
                names[m.group(1)]=m.group(2).strip()
for g in games:
    g['team_names']={g['teams'][0]['code']:names.get(g['teams'][0]['code'],g['teams'][0]['code']),
                     g['teams'][1]['code']:names.get(g['teams'][1]['code'],g['teams'][1]['code'])}
print('team names',len(names), file=sys.stderr)
print(json.dumps(names,ensure_ascii=False), file=sys.stderr)

# rosters
doc=pymupdf.open('raw/rio2016.pdf')
ro=parse_rosters(doc,'rio2016')
for r in ro:
    for pl in r['players']:
        m=re.match(r"^([\d.]+)/\s*(\d+)'\s*(\d+)", pl['height'])
        pl['height_m']=float(m.group(1)) if m else None
        pl['height_in']=(int(m.group(2))*12+int(m.group(3))) if m else None
        m2=re.match(r'^(\d{1,2}) ([A-Z]{3}) (\d{4})$', pl['dob'])
        pl['dob_iso']=f"{m2.group(3)}-{MONTH[m2.group(2)]:02d}-{int(m2.group(1)):02d}" if m2 else None

# standings
st=[]
for book,label,year,pdf in BOOKS:
    doc=pymupdf.open(pdf)
    pages=[7,116] if year==2016 else [10,109]
    st+=parse_summary(doc,book,pages)

# sibling
sib=json.load(open('build/sibling.json'))

json.dump(games, open('data_games.json','w'), ensure_ascii=False, separators=(',',':'))
json.dump(ro, open('data_rosters.json','w'), ensure_ascii=False, separators=(',',':'))
json.dump(st, open('data_standings.json','w'), ensure_ascii=False, separators=(',',':'))
json.dump(sib, open('data_sibling.json','w'), ensure_ascii=False, separators=(',',':'))
print('games',len(games),'rosters',len(ro),'standings',len(st))
