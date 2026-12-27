import json, re, statistics as st
from collections import defaultdict, Counter

G=json.load(open('data_games.json'))
RO=json.load(open('data_rosters.json'))
ST=json.load(open('data_standings.json'))
SIB=json.load(open('data_sibling.json'))

def num(x):
    if x is None: return None
    try: return int(x)
    except:
        try: return float(x)
        except: return None
def made(s):
    if not s or '/' not in str(s): return (None,None)
    a,b=str(s).split('/'); return (num(a),num(b))

# normalise team totals
for g in G:
    for t in g['teams']:
        T=t['totals']
        for k,pre in (('FG_MA','fg'),('P2_MA','p2'),('P3_MA','p3'),('FT_MA','ft')):
            m,a=made(T.get(k)); T[pre+'_m']=m; T[pre+'_a']=a
        for k,key in (('FG_PCT','fg_pct'),('P2_PCT','p2_pct'),('P3_PCT','p3_pct'),('FT_PCT','ft_pct'),
                      ('OR','oreb'),('DR','dreb'),('TOT','reb'),('AS','ast'),('TO','tov'),('ST','stl'),
                      ('BS','blk'),('PF','pf'),('FD','fd'),('+/-','pm'),('PTS','pts')):
            T[key]=num(T.get(k))
        for p in t['players']:
            if p.get('dnp'): continue
            p['min']=p.get('min_s')/60 if p.get('min_s') is not None else None
    g['total']=g['teams'][0]['score']+g['teams'][1]['score']
    g['margin']=abs(g['teams'][0]['score']-g['teams'][1]['score'])
    g['winner']=g['teams'][0]['code'] if g['teams'][0]['score']>g['teams'][1]['score'] else g['teams'][1]['code']
    g['ot']=g['n_periods']>4
    g['ot_periods']=max(0,g['n_periods']-4)

# tournament aggregates
tours={}
for g in G:
    key=(g['tournament'],g['gender'])
    T=tours.setdefault(key,{'tournament':g['tournament'],'gender':g['gender'],'games':[]})
    T['games'].append(g['id'])

teams=defaultdict(lambda: defaultdict(float))
team_rows={}
for g in G:
    key=(g['tournament'],g['gender'])
    for i,t in enumerate(g['teams']):
        opp=g['teams'][1-i]
        k=(g['tournament'],g['gender'],t['code'])
        r=team_rows.setdefault(k,{'tournament':g['tournament'],'gender':g['gender'],'code':t['code'],
            'name':g['team_names'].get(t['code'],t['code']),'gp':0,'w':0,'l':0,'pts_for':0,'pts_against':0,
            'q':[0,0,0,0],'fgm':0,'fga':0,'p2m':0,'p2a':0,'p3m':0,'p3a':0,'ftm':0,'fta':0,
            'oreb':0,'dreb':0,'reb':0,'ast':0,'tov':0,'stl':0,'blk':0,'pf':0,'fd':0,
            'bench':0,'paint':0,'fast':0,'second':0,'to_pts':0,'opp_bench':0,'opp_paint':0,
            'opp_fgm':0,'opp_fga':0,'opp_3m':0,'opp_3a':0,'opp_ftm':0,'opp_fta':0,'opp_oreb':0,'opp_tov':0,
            'biggest_lead':0,'games':[],'ot_games':0,'blanks':0})
        r['gp']+=1; r['games'].append(g['id'])
        if t['score']>opp['score']: r['w']+=1
        else: r['l']+=1
        if g['ot']: r['ot_games']+=1
        r['pts_for']+=t['score']; r['pts_against']+=opp['score']
        for j in range(4):
            if j<len(t['quarters']): r['q'][j]+=t['quarters'][j]
        T=t['totals']
        for k in ('fg_m','fg_a','p2_m','p2_a','p3_m','p3_a','ft_m','ft_a','oreb','dreb','reb','ast','tov','stl','blk','pf','fd'):
            key2={'fg_m':'fgm','fg_a':'fga','p2_m':'p2m','p2_a':'p2a','p3_m':'p3m','p3_a':'p3a','ft_m':'ftm','ft_a':'fta'}.get(k,k)
            r[key2]+= T.get(k) or 0
        O=opp['totals']
        r['opp_fgm']+=O.get('fg_m') or 0; r['opp_fga']+=O.get('fg_a') or 0
        r['opp_3m']+=O.get('p3_m') or 0; r['opp_3a']+=O.get('p3_a') or 0
        r['opp_ftm']+=O.get('ft_m') or 0; r['opp_fta']+=O.get('ft_a') or 0
        r['opp_oreb']+=O.get('oreb') or 0; r['opp_tov']+=O.get('tov') or 0
        S=g['stats']
        r['bench']+= (S['bench'][i] or 0); r['opp_bench']+= (S['bench'][1-i] or 0)
        r['paint']+= (S['paint'][i]['pts'] if S['paint'][i] else 0); r['opp_paint']+= (S['paint'][1-i]['pts'] if S['paint'][1-i] else 0)
        r['fast']+= (S['fast_break'][i] or 0); r['second']+= (S['second_chance'][i] or 0)
        r['to_pts']+= (S['to_points'][i] or 0)
        if S['biggest_lead'][i] is not None: r['biggest_lead']=max(r['biggest_lead'],S['biggest_lead'][i])
        r['blanks']+= sum(1 for v in (S['bench'][i],S['fast_break'][i],S['second_chance'][i],S['to_points'][i],S['biggest_lead'][i],S['lead_changes']) if v is None)
        if i==0:
            g['stats_ok']=True

# player aggregates
players={}
for g in G:
    for t in g['teams']:
        for p in t['players']:
            if p.get('dnp'): continue
            k=(g['tournament'],g['gender'],t['code'],p['no'],p['name'])
            r=players.setdefault(k,{'tournament':g['tournament'],'gender':g['gender'],'team':t['code'],'no':p['no'],'name':p['name'],
                'gp':0,'gs':0,'min':0.0,'pts':0,'reb':0,'oreb':0,'dreb':0,'ast':0,'tov':0,'stl':0,'blk':0,'pf':0,'fd':0,
                'fgm':0,'fga':0,'p2m':0,'p2a':0,'p3m':0,'p3a':0,'ftm':0,'fta':0,'pm':0,'games':[],'pts_list':[]})
            r['gp']+=1; r['gs']+= 1 if p.get('starter') else 0
            r['min']+= p.get('min') or 0
            for key in ('pts','reb','oreb','dreb','ast','tov','stl','blk','pf','fd','fg_m','fg_a','p2_m','p2_a','p3_m','p3_a','ft_m','ft_a','pm'):
                kk={'fg_m':'fgm','fg_a':'fga','p2_m':'p2m','p2_a':'p2a','p3_m':'p3m','p3_a':'p3a','ft_m':'ftm','ft_a':'fta'}.get(key,key)
                r[kk]+= p.get(key) or 0
            r['games'].append(g['id']); r['pts_list'].append(p.get('pts') or 0)

# sibling comparison (men only)
def norm(code):
    return {'NGA':'NGR'}.get(code,code)
sib_games=[x for x in SIB['games'] if x['season'] in (2016,2021)]
for x in sib_games: x['season']=2016 if x['season']==2016 else 2020
book_men=[g for g in G if g['gender']=='M']
pairs=[]
for sg in sib_games:
    yr=sg['season']
    cands=[g for g in book_men if g['year']==yr and {g['teams'][0]['code'],g['teams'][1]['code']}=={norm(sg['team_a']),norm(sg['team_b'])}]
    if len(cands)>1:
        same=[c for c in cands if c['date']==sg['date']]
        if len(same)==1: cands=same
        else:
            same=[c for c in cands if {c['teams'][0]['score'],c['teams'][1]['score']}=={sg['score_a'],sg['score_b']}]
            if len(same)==1: cands=same
    if len(cands)==1:
        g=cands[0]
        a=g['teams'][0]; b=g['teams'][1]
        # align: sibling team_a
        if a['code']==norm(sg['team_a']): sa,sb=a['score'],b['score']
        else: sa,sb=b['score'],a['score']
        pairs.append({'season':yr,'a':norm(sg['team_a']),'b':norm(sg['team_b']),'sib':[sg['score_a'],sg['score_b']],
                      'book':[sa,sb],'match':(sa==sg['score_a'] and sb==sg['score_b']),'game':g['id'],'date_sib':sg['date'],'date_book':g['date']})
print('sibling games',len(sib_games),'matched',len(pairs),'score match',sum(1 for p in pairs if p['match']))
print('unmatched', [(s['season'],s['team_a'],s['team_b']) for s in sib_games if not any(p['season']==s['season'] and {p['a'],p['b']}=={norm(s['team_a']),norm(s['team_b'])} for p in pairs)])

# sibling team totals comparison
sib_teams={}
for x in SIB['teams']:
    if x['season'] in (2016,2021): sib_teams[(2016 if x['season']==2016 else 2020,norm(x['code']))]=x
cmp=[]
for (tour,g,code),r in team_rows.items():
    if g!='M': continue
    yr=2016 if tour=='Rio 2016' else 2020
    s=sib_teams.get((yr,code))
    if not s: continue
    row={'tournament':tour,'code':code,'book':{'pf':r['pts_for'],'pa':r['pts_against'],'w':r['w'],'l':r['l'],'fgm':r['fgm'],'fga':r['fga'],
         'p3m':r['p3m'],'p3a':r['p3a'],'ftm':r['ftm'],'fta':r['fta'],'oreb':r['oreb'],'tov':r['tov'],'reb':r['reb'],'ast':r['ast'],'gp':r['gp']},
         'sib':{'pf':s['pts_for'],'pa':s['pts_against'],'w':s['wins'],'l':s['losses'],'fgm':s['t_fgm'],'fga':s['t_fga'],
                'p3m':s['t_tpm'],'p3a':s['t_tpa'],'ftm':s['t_ftm'],'fta':s['t_fta'],'oreb':s['t_oreb'],'tov':s['t_tov'],
                'reb':round(s['reb_pg']*s['games_comp']),'ast':round(s['ast_pg']*s['games_comp']),'gp':s['games_comp']}}
    cmp.append(row)
diffs=Counter()
for row in cmp:
    for k in row['book']:
        b=row['book'][k]; s=row['sib'][k]
        if s is None: continue
        if abs((b or 0)-s)>0.51: diffs[k]+=1
print('team-total diffs vs sibling', dict(diffs), 'of', len(cmp),'teams')

# attendance
rio_att=[g['attendance'] for g in G if g['book']=='rio2016' and g['attendance']]
print('rio attendance games',len(rio_att),'sum',sum(rio_att),'sibling spectators_sum 2016',[e for e in [288980]][0])

# quality inventory
inv={}
inv['games_total']=len(G)
inv['ot_games']=[{'id':g['id'],'periods':g['n_periods']} for g in G if g['ot']]
inv['no_attendance']=[g['id'] for g in G if g['attendance'] is None]
inv['blank_lead_changes']=[g['id'] for g in G if g['stats']['lead_changes'] is None]
inv['blank_times_tied']=[g['id'] for g in G if g['stats']['times_tied'] is None]
inv['blank_bench']=[(g['id'],i) for g in G for i in (0,1) if g['stats']['bench'][i] is None]
inv['blank_fast']=[(g['id'],i) for g in G for i in (0,1) if g['stats']['fast_break'][i] is None]
inv['blank_second']=[(g['id'],i) for g in G for i in (0,1) if g['stats']['second_chance'][i] is None]
inv['blank_topts']=[(g['id'],i) for g in G for i in (0,1) if g['stats']['to_points'][i] is None]
inv['blank_lead']=[(g['id'],i) for g in G for i in (0,1) if g['stats']['biggest_lead'][i] is None]
inv['blank_timeleading']=[(g['id'],i) for g in G for i in (0,1) if not g['stats']['time_leading'][i]]
print(json.dumps({k:(len(v) if isinstance(v,list) else v) for k,v in inv.items()},indent=0))

out={'games':G,'rosters':RO,'standings':ST,'teams':list(team_rows.values()),'players':list(players.values()),
     'sibling_games':pairs,'sibling_teams':cmp,'inventory':inv}
json.dump(out, open('data_agg.json','w'), ensure_ascii=False, separators=(',',':'))
print('teams',len(team_rows),'players',len(players))
print('points 2016M', sum(g['total'] for g in G if g['gender']=='M' and g['year']==2016))
print('points 2020M', sum(g['total'] for g in G if g['gender']=='M' and g['year']==2020))
print('points 2016W', sum(g['total'] for g in G if g['gender']=='W' and g['year']==2016))
print('points 2020W', sum(g['total'] for g in G if g['gender']=='W' and g['year']==2020))
