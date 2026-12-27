import pymupdf, re, json
from collections import defaultdict

def page_rows(p, tol=1.6):
    rows=defaultdict(list)
    for w in p.get_text('words'):
        x0,y0,x1,y1,t=w[0],w[1],w[2],w[3],w[4]
        key=None
        for k in rows:
            if abs(k-y0)<=tol: key=k; break
        rows[key if key is not None else y0].append((x0,y0,x1,y1,t))
    return [(y,sorted(rows[y],key=lambda z:z[0])) for y in sorted(rows)]

def inband(row,x0,x1):
    return [t[4] for t in row if x0<= (t[0]+t[2])/2 <= x1]

# ---------- rosters (Rio only) ----------
def parse_rosters(doc, book):
    out=[]
    for p in doc:
        t=p.get_text()
        if 'Team Roster' not in t: continue
        rows=page_rows(p)
        # team code/name
        team=None; teamname=None
        for y,r in rows:
            line=' '.join(x[4] for x in r)
            m=re.match(r'^([A-Z]{3}) - (.+)$', line)
            if m: team,teamname=m.group(1),m.group(2); break
        gender='W' if ('Women' in t or 'Feminino' in t) else 'M'
        players=[]; avg=None; coach=None
        started=False
        for y,r in rows:
            txts=[x[4] for x in r]
            line=' '.join(txts)
            if 'Date' in txts and 'Birth' in txts: started=True; continue
            if not started: continue
            if line.startswith('Team Average'):
                avg={'height':inband(r,225,300),'age':inband(r,360,385),'int':inband(r,535,580)}; continue
            if line.startswith('Coach'):
                coach=line[5:].split('Team Uniform Colour')[0].strip(); continue
            if 'Legend' in line or line.startswith('Number of games played') or line.startswith('Note:'):
                break
            if re.match(r'^\d{1,2}$', txts[0]):
                no=int(txts[0])
                name=' '.join(t for t in inband(r,58,185)).strip()
                pos=' '.join(inband(r,185,228)).strip()
                height=' '.join(inband(r,228,300)).strip()
                dob=' '.join(inband(r,300,360)).strip()
                age=inband(r,360,385)
                club=' '.join(inband(r,385,535)).strip()
                ig=inband(r,535,580)
                players.append({'no':no,'name':name,'pos':pos,'height':height,'dob':dob,'age':int(age[0]) if age and age[0].isdigit() else None,'club':club,'int_games':int(ig[0]) if ig and ig[0].isdigit() else None})
            elif players and txts:
                # continuation line (long club or name wrap)
                extra=' '.join(t[4] for t in r if t[0]>=380)
                if extra: players[-1]['club']=(players[-1]['club']+' '+extra).strip()
        out.append({'book':book,'page':p.number+1,'gender':gender,'team':team,'team_name':teamname,'players':players,'avg':avg,'coach':coach})
    return out

def main():
    doc=pymupdf.open('raw/rio2016.pdf')
    ro=parse_rosters(doc,'rio2016')
    json.dump(ro, open('build/rosters.json','w'), ensure_ascii=False, indent=1)
    print('roster pages', len(ro))
    for r in ro[:2]:
        print(r['team'],r['team_name'],r['gender'],r['coach'],r['avg'])
        for pl in r['players']: print('  ',pl)
    print('counts', [len(r['players']) for r in ro])
if __name__=='__main__':
    main()

# ---------- tournament summary: groups, final standings, bracket ----------
BANDS={
 'rio2016':dict(rank=(25,45),code=(55,80),gp=(352,375),w=(385,405),l=(415,435),pf=(443,465),pa=(475,495),df=(505,530),pts=(543,565),
                frank=(450,480),fcode=(470,500),fgp=(515,535),fwl=(540,565)),
 'tokyo2020':dict(rank=(30,48),code=(66,92),gp=(315,330),w=(350,370),l=(390,405),pf=(425,440),pa=(460,475),df=(498,516),pts=(543,558),
                frank=(455,481),fcode=(478,502),fgp=(518,536),fwl=(545,562)),
}
def parse_summary(doc, book, gender_pages):
    res=[]
    B=BANDS[book]
    for pg in gender_pages:
        p=doc[pg-1]
        rows=page_rows(p)
        t=p.get_text()
        gender='W' if ('Women' in t or 'Feminino' in t or '女子' in t) else 'M'
        item={'book':book,'page':pg,'gender':gender,'groups':[],'final':[],'bracket':[]}
        # group blocks
        cur=None
        for y,r in rows:
            txts=[x[4] for x in r]
            line=' '.join(txts)
            m=re.match(r'^Group ([A-C])\b', line)
            if m and 'Rank' not in line: cur={'group':m.group(1),'rows':[]}; item['groups'].append(cur); continue
            if txts and re.match(r'^\d$',txts[0]) and txts[0]=='1' and 'Rank' in txts: continue
            # team row: rank at x<40, team code at 55-80
            code=inband(r,*B['code'])
            rank=inband(r,*B['rank'])
            if cur is not None and len(code)==1 and re.match(r'^[A-Z]{3}$',code[0]) and len(rank)==1 and rank[0].isdigit():
                gp=inband(r,*B['gp']); w=inband(r,*B['w']); l=inband(r,*B['l'])
                pf=inband(r,*B['pf']); pa=inband(r,*B['pa']); df=inband(r,*B['df']); pts=inband(r,*B['pts'])
                if gp and w and l and pf and pa:
                    cur['rows'].append({'rank':int(rank[0]),'team':code[0],'gp':int(gp[0]),'w':int(w[0]),'l':int(l[0]),'pf':int(pf[0]),'pa':int(pa[0]),'diff':df[0] if df else None,'pts':pts[0] if pts else None})
            # final standings rows
            if 'Final' in txts and 'Standings' in txts: cur='FINAL'; continue
            if cur=='FINAL':
                code=inband(r,*B['fcode'])
                rank=inband(r,*B['frank'])
                gp=inband(r,*B['fgp']); wl=inband(r,*B['fwl'])
                if len(code)==1 and re.match(r'^[A-Z]{3}$',code[0]):
                    rk=rank[0] if rank and rank[0].isdigit() else None
                    if rk is None:
                        # medal rows: gold/silver/bronze with no rank printed in Tokyo
                        pass
                    item['final'].append({'rank':int(rk) if rk else None,'team':code[0],'gp':int(gp[0]) if gp and gp[0].isdigit() else None,'wl':wl[0] if wl else None,'medal':('Gold' if 'Gold' in txts else 'Silver' if 'Silver' in txts else 'Bronze' if 'Bronze' in txts else None)})
        res.append(item)
    return res

def parse_overall_team_stats(doc, book, pages):
    out=[]
    for pg in pages:
        p=doc[pg-1]; rows=page_rows(p); t=p.get_text()
        gender='W' if ('Women' in t or 'Feminino' in t or '女子' in t) else 'M'
        cur=None
        for y,r in rows:
            txts=[x[4] for x in r]
            if len(txts)>=3 and re.match(r'^[A-Z]{3}$',txts[0]) and txts[1].isdigit() and txts[2] in ('For','Agn.'):
                code=txts[0]; gp=int(txts[1]); side=txts[2]
                rest=[x[4] for x in r[3:]]
                cur={'team':code,'gp':gp,'side':side,'vals':rest}
                out.append({'book':book,'gender':gender,'page':pg,**cur})
            elif cur and txts and re.match(r'^[A-Z]{3}$',txts[0]) is None and txts[0] in ('Agn.',):
                pass
        # continuation rows: 'Agn.' rows appear as separate lines with only numbers
    return out
