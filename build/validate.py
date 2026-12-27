import json, sys
G=json.load(open('build/games_raw.json'))
def n(v):
    try: return int(v)
    except: return None
prob=[]
def add(kind, g, detail): prob.append((kind, g['book'], g['page'], g.get('game_no'), detail))

for g in G:
    tag=f"{g['book']} p{g['page']} G{g['game_no']}"
    # quarters
    qs=g['quarters']
    if len(qs)!=4: add('quarters_count',g,f"{len(qs)} periods")
    s1=sum(q[0] for q in qs); s2=sum(q[1] for q in qs)
    if s1!=g['score1'] or s2!=g['score2']:
        add('quarter_sum',g,f"Q sum {s1}-{s2} vs final {g['score1']}-{g['score2']} q={qs}")
    # splits vs quarters
    sp=g.get('splits',{})
    for code,fin in ((g['team1'],g['score1']),(g['team2'],g['score2'])):
        v=sp.get(code)
        if not v: add('no_splits',g,code); continue
        if v[-1]!=fin: add('split_final',g,f"{code} split last {v[-1]} vs {fin}")
        ends=[1,3,5,7]+list(range(8,len(v)))
        q=[v[ends[0]]]+[v[ends[i]]-v[ends[i-1]] for i in range(1,len(ends))]
        idx=0 if code==g['team1'] else 1
        qf=[x[idx] for x in g['quarters']]
        if q!=qf: add('split_vs_quarter',g,f"{code} split-derived {q} vs printed {qf}")
    # blocks
    for b in g['blocks']:
        tot=b.get('totals',{})
        sums={}
        for k in ['OR','DR','TOT','AS','TO','ST','BS','PF','FD','PTS']:
            sums[k]=sum(n(r.get(k)) or 0 for r in b['rows'])
        for k in ['OR','DR','TOT','AS','TO','ST','BS','PF','FD','PTS']:
            tv=n(tot.get(k))
            tr=b.get('team_rebounds',{}).get(k)
            trn=n(tr) if tr else 0
            if tv is None: continue
            if sums[k]!=tv:
                # team rebounds add to OR/DR/TOT
                if sums[k]+trn==tv: continue
                add('player_sum_vs_totals',g,f"{b['team']} {k} players={sums[k]} +team={trn} printed totals={tv}")
        # PTS per player
        for r in b['rows']:
            p2,p3,ft=r.get('P2_MA_M'),r.get('P3_MA_M'),r.get('FT_MA_M')
            pts=n(r.get('PTS'))
            if pts is None: add('no_pts',g,f"{b['team']} {r['_name']} raw={r['_raw']}"); continue
            if p2 is None and p3 is None and ft is None:
                if pts!=0: add('pts_without_shots',g,f"{b['team']} {r['_name']} pts={pts} raw={r['_raw']}")
                continue
            calc=2*(p2 or 0)+3*(p3 or 0)+(ft or 0)
            if calc!=pts: add('pts_formula',g,f"{b['team']} {r['_name']} 2P={p2} 3P={p3} FT={ft} calc={calc} printed={pts}")
            # TOT = OR+DR
            orr,dr,tt=n(r.get('OR')),n(r.get('DR')),n(r.get('TOT'))
            if tt is not None and (orr or 0)+(dr or 0)!=tt: add('reb_sum',g,f"{b['team']} {r['_name']} OR={orr} DR={dr} TOT={tt}")
        # team totals PTS vs game score
        code=b['team']; fin=g['score1'] if code==g['team1'] else g['score2']
        if n(tot.get('PTS'))!=fin: add('team_total_vs_score',g,f"{code} totals PTS {tot.get('PTS')} vs score {fin}")
        # unassigned tokens
        for r in b['rows']:
            if r.get('_unassigned'): add('unassigned',g,f"{b['team']} {r['_name']} {r['_unassigned']} raw={r['_raw']}")
from collections import Counter
c=Counter(p[0] for p in prob)
print('TOTAL problems', len(prob)); print(c)
for kind in c:
    print('=====',kind)
    for p in [x for x in prob if x[0]==kind][:12]: print('  ',p[1],p[2],'G'+str(p[3]),p[4][:200])
