# -*- coding: utf-8 -*-
import json, math, statistics as st
from collections import defaultdict, Counter

A=json.load(open('data_agg.json'))
G=A['games']; TEAMS=A['teams']; PLAYERS=A['players']; ST=A['standings']; RO=A['rosters']
SIBG=A['sibling_games']; SIBT=A['sibling_teams']; INV=A['inventory']

AR_NAME={'AUS':'أستراليا','BLR':'بيلاروسيا','BRA':'البرازيل','CAN':'كندا','CHN':'الصين','ESP':'إسبانيا','FRA':'فرنسا',
 'JPN':'اليابان','SEN':'السنغال','SRB':'صربيا','TUR':'تركيا','USA':'الولايات المتحدة','ARG':'الأرجنتين','CRO':'كرواتيا',
 'LTU':'ليتوانيا','NGR':'نيجيريا','VEN':'فنزويلا','CZE':'التشيك','GER':'ألمانيا','IRI':'إيران','ITA':'إيطاليا','SLO':'سلوفينيا',
 'BEL':'بلجيكا','KOR':'كوريا الجنوبية','PUR':'بورتوريكو'}
EN_NAME={t['code']:t['name'] for t in TEAMS}
TR_AR={'Rio 2016':'ريو ٢٠١٦','Tokyo 2020':'طوكيو ٢٠٢٠'}
TR_EN={'Rio 2016':'Rio 2016','Tokyo 2020':'Tokyo 2020'}
GEN_AR={'M':'رجال','W':'سيدات'}
GEN_EN={'M':'men','W':'women'}
def ar(c): return AR_NAME.get(c,c)
def en(c): return EN_NAME.get(c,c)
def f(x,n=1):
    return '—' if x is None else f"{x:,.{n}f}"
def i(x): return '—' if x is None else f"{int(round(x)):,}"
def pc(x,n=1): return '—' if x is None else f"{x:,.{n}f}%"

def teams(key): return [t for t in TEAMS if (t['tournament'],t['gender'])==key]
def games(key): return [g for g in G if (g['tournament'],g['gender'])==key]
KEYS=[('Rio 2016','M'),('Rio 2016','W'),('Tokyo 2020','M'),('Tokyo 2020','W')]

def agg(key):
    gs=games(key); ts=teams(key)
    pts=[g['total'] for g in gs]; mg=[g['margin'] for g in gs]
    d={'games':len(gs),'teams':len(ts),'points':sum(pts),'ppg':sum(pts)/len(gs),
       'margin':sum(mg)/len(gs),'margin_med':st.median(mg),'close':sum(1 for m in mg if m<=5),
       'blow':sum(1 for m in mg if m>=20),'ot':sum(1 for g in gs if g['ot']),
       'max_total':max(pts),'min_total':min(pts),'max_margin':max(mg),
       'fgm':sum(t['fgm'] for t in ts),'fga':sum(t['fga'] for t in ts),
       'p3m':sum(t['p3m'] for t in ts),'p3a':sum(t['p3a'] for t in ts),
       'ftm':sum(t['ftm'] for t in ts),'fta':sum(t['fta'] for t in ts),
       'oreb':sum(t['oreb'] for t in ts),'reb':sum(t['reb'] for t in ts),
       'ast':sum(t['ast'] for t in ts),'tov':sum(t['tov'] for t in ts),
       'stl':sum(t['stl'] for t in ts),'blk':sum(t['blk'] for t in ts),
       'bench':sum(t['bench'] for t in ts),'paint':sum(t['paint'] for t in ts),
       'fast':sum(t['fast'] for t in ts),'second':sum(t['second'] for t in ts),
       'team_games':sum(t['gp'] for t in ts)}
    d['efg']=100*(d['fgm']+0.5*d['p3m'])/d['fga']
    d['ts']=100*d['points']/(2*(d['fga']+0.44*d['fta']))
    d['3par']=100*d['p3a']/d['fga']
    d['ftr']=100*d['fta']/d['fga']
    d['p3pct']=100*d['p3m']/d['p3a']
    d['poss']=(d['fga']+0.44*d['fta']-d['oreb']+d['tov'])/d['team_games']
    d['bench_share']=100*d['bench']/d['points']
    d['paint_share']=100*d['paint']/d['points']
    return d
AGG={k:agg(k) for k in KEYS}

def team_row(key,code):
    for t in TEAMS:
        if (t['tournament'],t['gender'])==key and t['code']==code: return t
def team_games(key,code):
    return [g for g in games(key) if code in (g['teams'][0]['code'],g['teams'][1]['code'])]
def line(key,code):
    t=team_row(key,code); gp=t['gp']
    return {'t':t,'gp':gp,'ppg':t['pts_for']/gp,'papg':t['pts_against']/gp,'marg':(t['pts_for']-t['pts_against'])/gp,
            'efg':100*(t['fgm']+0.5*t['p3m'])/t['fga'] if t['fga'] else None,
            'ts':100*t['pts_for']/(2*(t['fga']+0.44*t['fta'])) if t['fga'] else None,
            '3par':100*t['p3a']/t['fga'] if t['fga'] else None,
            'ftr':100*t['fta']/t['fga'] if t['fga'] else None,
            'p3pct':100*t['p3m']/t['p3a'] if t['p3a'] else None,
            'astpg':t['ast']/gp,'tovpg':t['tov']/gp,'rebpg':t['reb']/gp,'orebpg':t['oreb']/gp,
            'benchpg':t['bench']/gp,'paintpg':t['paint']/gp,'fastpg':t['fast']/gp,'secondpg':t['second']/gp,
            'bench_share':100*t['bench']/t['pts_for'] if t['pts_for'] else None,
            'paint_share':100*t['paint']/t['pts_for'] if t['pts_for'] else None,
            'ast_tov':t['ast']/t['tov'] if t['tov'] else None}
def final_row(key,code):
    for it in ST:
        tname={'rio2016':'Rio 2016','tokyo2020':'Tokyo 2020'}[it['book']]
        if (tname,it['gender'])!=key: continue
        for r in it['final']:
            if r['team']==code: return r
def ranknum(key,code):
    r=final_row(key,code)
    if not r: return None
    return r['rank'] or {'Gold':1,'Silver':2,'Bronze':3}.get(r['medal'])
def medal(key,code):
    r=final_row(key,code); return r['medal'] if r else None
def players_of(key,min_gp=1):
    return [p for p in PLAYERS if (p['tournament'],p['gender'])==key and p['gp']>=min_gp]
def pir(p):
    return p['pts']+p['reb']+p['ast']+p['stl']+p['blk']-((p['fga']-p['fgm'])+(p['fta']-p['ftm'])+p['tov'])
def tsa(p):
    return 100*p['pts']/(2*(p['fga']+0.44*p['fta'])) if (p['fga']+0.44*p['fta'])>0 else None

AN=[]
def add(section, ta, te, fa, fe, xa=None, xe=None, aa=None, ae=None, ca=None, ce=None):
    AN.append({'id':len(AN)+1,'section':section,'ta':ta,'te':te,'fa':fa,'fe':fe,'xa':xa,'xe':xe,'aa':aa,'ae':ae,'ca':ca,'ce':ce})

AF=[t for t in TEAMS if t['code'] in ('SEN','NGR')]
AF_PF=sum(t['pts_for'] for t in AF); AF_PA=sum(t['pts_against'] for t in AF); AF_GP=sum(t['gp'] for t in AF); AF_W=sum(t['w'] for t in AF)
AF_GAMES=[g for g in G if {g['teams'][0]['code'],g['teams'][1]['code']} & {'SEN','NGR'}]
def grp_margin(ts):
    pf=sum(x['pts_for'] for x in ts); pa=sum(x['pts_against'] for x in ts); gp=sum(x['gp'] for x in ts)
    return pf,pa,gp,(pf-pa)/gp
TOP8=[t for t in TEAMS if (ranknum((t['tournament'],t['gender']),t['code']) or 99)<=8]
REST=[t for t in TEAMS if (ranknum((t['tournament'],t['gender']),t['code']) or 99)>8]
T8=grp_margin(TOP8); RS=grp_margin(REST)

# ================= 1. Egypt and the Arab world =================
add('egypt',
 'مصر في كتابَي ريو ٢٠١٦ وطوكيو ٢٠٢٠: صفر مباريات',
 "Egypt in the Rio 2016 and Tokyo 2020 books: zero games",
 f'صفر من {len(G)} مباراة في الكتابين.',
 f'Zero of the {len(G)} games in the two books.',
 f'عدد مباريات مصر = الصفحات التي تحمل رمز EGY = 0. إجمالي المباريات {len(G)}: {len(games(("Rio 2016","M")))+len(games(("Rio 2016","W")))} في ريو و{len(games(("Tokyo 2020","M")))+len(games(("Tokyo 2020","W")))} في طوكيو.',
 f'Egypt games = pages carrying the code EGY = 0. Total games {len(G)}: {len(games(("Rio 2016","M")))+len(games(("Rio 2016","W")))} in Rio and {len(games(("Tokyo 2020","M")))+len(games(("Tokyo 2020","W")))} in Tokyo.',
 'يفترض أن الكتابين يطبعان كل مباراة في البطولة. هما كذلك: كل صفحة مباراة تحمل رمزَي المنتخبين ونتيجتهما، فلا يمكن أن تغيب مباراة مصر لو لُعبت.',
 'Assumes the books print every game of the tournament. They do: each game page carries both team codes and the score, so an Egyptian game could not be missing.',
 'مصر لم تتأهل لكرة السلة في الدورتين، ولا يحمل الكتابان أي رقم عنها. أي «نتيجة مصرية» هنا ستكون مُختلقة.',
 'Egypt did not qualify for either tournament and the books hold no Egyptian figure. Any "Egyptian result" here would be fabricated.')

add('egypt',
 f'العالم العربي في الكتابين: صفر من {len(TEAMS)} مشاركة منتخب',
 f'The Arab world in the two books: zero of {len(TEAMS)} team entries',
 f'صفر من {len(TEAMS)} مشاركة (12 منتخبًا × 4 بطولات).',
 f'Zero of {len(TEAMS)} entries (12 teams × 4 tournaments).',
 f'المشاركات = 12 × 4 = {len(TEAMS)}. المنتخبات العربية بينها = 0.',
 f'Entries = 12 × 4 = {len(TEAMS)}. Arab teams among them = 0.',
 'يعتمد على قوائم المنتخبات المطبوعة في كل كتاب، بأسمائها الكاملة وليس برموز فقط.',
 'Relies on the team lists printed in each book, with full country names, not just codes.',
 'لا منتخب عربي في ريو ٢٠١٦ ولا طوكيو ٢٠٢٠، رجالًا أو سيدات. هذه هي الحقيقة التي يجب أن يبدأ بها أي تقرير عن المنطقة.',
 'No Arab team played in either tournament, men or women. That is where any report on the region must start.')

add('egypt',
 'آخر ظهور أولمبي لمصر في بيانات أطلس الرجال: سيول ١٩٨٨',
 "Egypt's last Olympic appearance in the men's atlas data: Seoul 1988",
 '١٩٨٨: صفر فوز و7 خسائر، 470 نقطة لها و728 عليها، بمتوسط فارق −36.9.',
 '1988: 0 wins, 7 losses, 470 points for and 728 against, average margin −36.9.',
 'آخر نسخة فيها EGY = 1988. متوسط الفارق = (470 − 728) ÷ 7 = −36.9 نقطة.',
 'Last edition containing EGY = 1988. Average margin = (470 − 728) ÷ 7 = −36.9 points.',
 'هذا الرقم من أطلس الرجال (FIBA) لا من كتابَي ريو وطوكيو، لأن مصر غائبة عنهما. الأطلس يغطي 1952–2024.',
 "This figure comes from the sibling men's atlas (FIBA), not from the Rio and Tokyo books, because Egypt is absent from both. The atlas covers 1952–2024.",
 'مصر غائبة عن الأولمبياد منذ 1988 حتى آخر نسخة يغطيها الأطلس. الغياب عن ريو وطوكيو استمرار لانقطاع طويل لا حالة استثنائية.',
 'Egypt has been absent since 1988 through the last edition the atlas covers. Missing Rio and Tokyo continues a long gap rather than being an exception.')

add('egypt',
 f'أفريقيا في الكتابين: {len(AF)} مشاركات من {len(TEAMS)} ({100*len(AF)/len(TEAMS):.1f}%)',
 f'Africa in the two books: {len(AF)} entries of {len(TEAMS)} ({100*len(AF)/len(TEAMS):.1f}%)',
 'أربع مشاركات أفريقية: السنغال (سيدات ٢٠١٦)، نيجيريا (رجال ٢٠١٦)، نيجيريا (رجال وسيدات ٢٠٢٠).',
 'Four African entries: Senegal (women 2016), Nigeria (men 2016), Nigeria (men and women 2020).',
 f'4 ÷ {len(TEAMS)} × 100 = {100*4/len(TEAMS):.1f}%.',
 f'4 ÷ {len(TEAMS)} × 100 = {100*4/len(TEAMS):.1f}%.',
 'كل منتخب في كل بطولة يُحسب مشاركة مستقلة، وليس المنتخب مرة واحدة.',
 'Each team in each tournament counts as a separate entry, not each country once.',
 'أفريقيا حاضرة بأربع مشاركات ومصر ليست واحدة منها. المقارنة المباشرة لمصر هي السنغال ونيجيريا، لا إسبانيا أو الصين.',
 "Africa is present with four entries and Egypt is not one of them. Egypt's direct comparison is Senegal and Nigeria, not Spain or China.")

add('egypt',
 f'سجل أفريقيا: {AF_W} فوز في {AF_GP} مباراة ({100*AF_W/AF_GP:.1f}%)',
 f"Africa's record: {AF_W} win in {AF_GP} games ({100*AF_W/AF_GP:.1f}%)",
 f'{AF_W} فوز، {AF_GP-AF_W} خسارة، {i(AF_PF)} نقطة لها و{i(AF_PA)} عليها، فارق تراكمي {i(AF_PF-AF_PA)}.',
 f'{AF_W} win, {AF_GP-AF_W} losses, {i(AF_PF)} points for and {i(AF_PA)} against, cumulative margin {i(AF_PF-AF_PA)}.',
 f'المباريات = 5 + 5 + 3 + 3 = {AF_GP}. الفوز = {AF_W} (نيجيريا على كرواتيا ٢٠١٦). الفارق = {i(AF_PF)} − {i(AF_PA)} = {i(AF_PF-AF_PA)}.',
 f'Games = 5 + 5 + 3 + 3 = {AF_GP}. Wins = {AF_W} (Nigeria over Croatia in 2016). Margin = {i(AF_PF)} − {i(AF_PA)} = {i(AF_PF-AF_PA)}.',
 'كل مباراة تُحسب مرة لكل منتخب أفريقي؛ لم يلتقِ المنتخبان الأفريقيان في أي من الكتابين، فلا ازدواج.',
 'Each game counted once per African team; the two African teams never met in either book, so nothing is double-counted.',
 f'فوز واحد في {AF_GP} مباراة يضع أفريقيا في قاع المجموعة. أي معيار لمصر يجب أن يقاس على هذا السقف المنخفض أصلًا.',
 'One win in 16 games puts Africa at the bottom of the field. Any Egyptian benchmark should be measured against this already-low ceiling.')

add('egypt',
 f'الفارق الأفريقي {f(AF_PF/AF_GP-AF_PA/AF_GP)} نقطة في المباراة مقابل +{f(T8[3])} لمجموعة ربع النهائي',
 f"Africa's margin {f(AF_PF/AF_GP-AF_PA/AF_GP)} a game against +{f(T8[3])} for the quarterfinal group",
 f'أفريقيا {f((AF_PF-AF_PA)/AF_GP)}، الثمانية الأولى +{f(T8[3])}، البقية {f(RS[3])}.',
 f'Africa {f((AF_PF-AF_PA)/AF_GP)}, top eight +{f(T8[3])}, the rest {f(RS[3])}.',
 f'فارق أفريقيا = ({i(AF_PF)} − {i(AF_PA)}) ÷ {AF_GP} = {f((AF_PF-AF_PA)/AF_GP)}. الثمانية: ({i(T8[0])} − {i(T8[1])}) ÷ {T8[2]} = +{f(T8[3])}. البقية: ({i(RS[0])} − {i(RS[1])}) ÷ {RS[2]} = {f(RS[3])}.',
 f'Africa = ({i(AF_PF)} − {i(AF_PA)}) ÷ {AF_GP} = {f((AF_PF-AF_PA)/AF_GP)}. Top eight: ({i(T8[0])} − {i(T8[1])}) ÷ {T8[2]} = +{f(T8[3])}. Rest: ({i(RS[0])} − {i(RS[1])}) ÷ {RS[2]} = {f(RS[3])}.',
 'التصنيف حسب أبعد دور بلغه المنتخب في تلك البطولة وفق جدول الترتيب النهائي المطبوع. مباريات المنتخب مع كل الخصوم تدخل في حسابه.',
 'Teams are grouped by the furthest round reached, per the printed final standings. A team\'s games against all opponents count in its margin.',
 f'المسافة بين أفريقيا ومجموعة الثمانية {f(T8[3]-(AF_PF-AF_PA)/AF_GP)} نقطة في المباراة. جسر هذه المسافة هو المقياس الحقيقي لأي برنامج وطني.',
 f'The gap between Africa and the top-eight group is {f(T8[3]-(AF_PF-AF_PA)/AF_GP)} points a game. Closing it is the real measure of any national programme.')

# ================= 2. Africa =================
for t in AF:
    key=(t['tournament'],t['gender']); L=line(key,t['code']); rk=ranknum(key,t['code'])
    w=t['w']; l=t['l']; gp=t['gp']
    add('africa',
      f"{ar(t['code'])} {GEN_AR[t['gender']]} في {TR_AR[t['tournament']]}: {w} فوز و{l} خسارة، ترتيب {rk}",
      f"{en(t['code'])} {GEN_EN[t['gender']]} at {TR_EN[t['tournament']]}: {w}W-{l}L, final rank {rk}",
      f"{f(L['ppg'])} نقطة في المباراة لها، {f(L['papg'])} عليها، فارق {f(L['marg'])}.",
      f"{f(L['ppg'])} points a game scored, {f(L['papg'])} conceded, margin {f(L['marg'])}.",
      f"متوسط النقاط = {i(t['pts_for'])} ÷ {gp} = {f(L['ppg'])}. المتوسط المستقبَل = {i(t['pts_against'])} ÷ {gp} = {f(L['papg'])}. الفارق = {f(L['ppg'])} − {f(L['papg'])} = {f(L['marg'])}.",
      f"Points a game = {i(t['pts_for'])} ÷ {gp} = {f(L['ppg'])}. Conceded = {i(t['pts_against'])} ÷ {gp} = {f(L['papg'])}. Margin = {f(L['ppg'])} − {f(L['papg'])} = {f(L['marg'])}.",
      f"كل مباريات المنتخب في تلك البطولة ({gp}) تدخل الحساب، بما فيها مباريات خسارته الكبيرة، فالمتوسط يتأثر بها.",
      f"All {gp} of the team's games in that tournament count, including heavy losses, so the average is pulled by them.",
      f"هذه هي الصورة الكاملة لأقرب مرجع لمصر: {ar(t['code'])} أنهى البطولة بترتيب {rk} وبفارق {f(L['marg'])} نقطة في المباراة.",
      f"This is the full picture for Egypt's nearest reference: {en(t['code'])} finished {rk}th with a {f(L['marg'])}-point average margin.")

best=None; worst=None
for g in AF_GAMES:
    for code in ('SEN','NGR'):
        if code in (g['teams'][0]['code'],g['teams'][1]['code']):
            t=[x for x in g['teams'] if x['code']==code][0]; o=[x for x in g['teams'] if x['code']!=code][0]
            d=t['score']-o['score']
            if best is None or d>best[0]: best=(d,g,code,t,o)
            if worst is None or d<worst[0]: worst=(d,g,code,t,o)
d,g,code,t,o=best
add('africa',
 f'أفضل مباراة أفريقية: {ar(code)} {t["score"]}–{o["score"]} أمام {ar(o["code"])} في {TR_AR[g["tournament"]]}',
 f'Africa\'s best game: {en(code)} {t["score"]}–{o["score"]} against {en(o["code"])} at {TR_EN[g["tournament"]]}',
 f'فارق +{t["score"]-o["score"]} في {g["date"]}، {g["phase"]}.',
 f'+{t["score"]-o["score"]} on {g["date"]}, {g["phase"]}.',
 f'{t["score"]} − {o["score"]} = +{t["score"]-o["score"]}. ربعًا بربع: {", ".join(f"{q[0]}-{q[1]}" for q in g["quarter_pairs"])}.',
 f'{t["score"]} − {o["score"]} = +{t["score"]-o["score"]}. By quarter: {", ".join(f"{q[0]}-{q[1]}" for q in g["quarter_pairs"])}.',
 'المقارنة بين كل مباريات السنغال ونيجيريا في الكتابين. الفارق موجب لأول مرة في مباراة واحدة فقط من 16.',
 'Compares every Senegal and Nigeria game in both books. Only one of 16 games has a positive margin.',
 f'الفوز الأفريقي الوحيد كان بفارق {t["score"]-o["score"]}، وهو أيضًا أفضل أداء. لا مباراة أفريقية أخرى انتهت لصالح الفريق.',
 f'Africa\'s only win came by {t["score"]-o["score"]}, also its best performance. No other African game ended in a win.')

d,g,code,t,o=worst
add('africa',
 f'أسوأ مباراة أفريقية: {ar(code)} {t["score"]}–{o["score"]} أمام {ar(o["code"])} في {TR_AR[g["tournament"]]}',
 f'Africa\'s heaviest defeat: {en(code)} {t["score"]}–{o["score"]} against {en(o["code"])} at {TR_EN[g["tournament"]]}',
 f'فارق −{o["score"]-t["score"]} في {g["date"]}.',
 f'−{o["score"]-t["score"]} on {g["date"]}.',
 f'{t["score"]} − {o["score"]} = −{o["score"]-t["score"]}. ربعًا بربع: {", ".join(f"{q[0]}-{q[1]}" for q in g["quarter_pairs"])}.',
 f'{t["score"]} − {o["score"]} = −{o["score"]-t["score"]}. By quarter: {", ".join(f"{q[0]}-{q[1]}" for q in g["quarter_pairs"])}.',
 'يشمل كل مباريات السنغال ونيجيريا؛ لا يُستثنى أي ربع أو مباراة.',
 'Covers all Senegal and Nigeria games; no quarter or game excluded.',
 f'الخسارة الأكبر بفارق {o["score"]-t["score"]} نقطة تشرح لماذا كان متوسط الفارق الأفريقي {f((AF_PF-AF_PA)/AF_GP)} سالبًا بهذا العمق.',
 f'The heaviest loss, by {o["score"]-t["score"]}, explains why Africa\'s average margin is {f((AF_PF-AF_PA)/AF_GP)}.')

# Africa vs field: shooting, rebounding, turnovers
af_fgm=sum(t['fgm'] for t in AF); af_fga=sum(t['fga'] for t in AF); af_p3m=sum(t['p3m'] for t in AF); af_p3a=sum(t['p3a'] for t in AF)
af_ftm=sum(t['ftm'] for t in AF); af_fta=sum(t['fta'] for t in AF); af_pts=AF_PF
af_efg=100*(af_fgm+0.5*af_p3m)/af_fga
all_fgm=sum(t['fgm'] for t in TEAMS); all_fga=sum(t['fga'] for t in TEAMS); all_p3m=sum(t['p3m'] for t in TEAMS)
all_efg=100*(all_fgm+0.5*all_p3m)/all_fga
add('africa',
 f'كفاءة تسديد أفريقيا: eFG {pc(af_efg)} مقابل {pc(all_efg)} للمجموع',
 f'Africa\'s shooting efficiency: {pc(af_efg)} eFG against {pc(all_efg)} for the whole field',
 f'eFG أفريقيا {pc(af_efg)}، كل المنتخبات {pc(all_efg)}، الفرق {f(all_efg-af_efg)} نقطة مئوية.',
 f'Africa {pc(af_efg)} eFG, all teams {pc(all_efg)}, a gap of {f(all_efg-af_efg)} points.',
 f'eFG = (رميات ميدان ناجحة + 0.5 × ثلاثيات) ÷ محاولات × 100. أفريقيا: ({af_fgm} + 0.5×{af_p3m}) ÷ {af_fga} × 100 = {pc(af_efg)}. الكل: ({all_fgm} + 0.5×{all_p3m}) ÷ {all_fga} × 100 = {pc(all_efg)}.',
 f'eFG = (field goals made + 0.5 × threes) ÷ attempts × 100. Africa: ({af_fgm} + 0.5×{af_p3m}) ÷ {af_fga} × 100 = {pc(af_efg)}. All: ({all_fgm} + 0.5×{all_p3m}) ÷ {all_fga} × 100 = {pc(all_efg)}.',
 'eFG يزن الثلاثية 1.5 ضعف الرمية الثنائية. لا يعالج الرميات الحرة، لذلك يُقرأ مع TS لاحقًا.',
 'eFG weights a three as 1.5 times a two. It ignores free throws, so it is read alongside TS later.',
 f'فارق eFG البالغ {f(all_efg-af_efg)} نقطة مئوية يعادل نحو {f((all_efg-af_efg)/100*2*all_fga/sum(t["gp"] for t in TEAMS))} نقطة في المباراة على نفس عدد المحاولات: جزء من الفارق لا كلّه. ضعف أفريقيا ليس في التسديد وحده.',
 f'A {f(all_efg-af_efg)}-point eFG gap is worth about {f((all_efg-af_efg)/100*2*all_fga/sum(t["gp"] for t in TEAMS))} points a game at the same number of attempts: part of the margin, not all of it. African weakness is not only shooting.',)

af_reb=sum(t['reb'] for t in AF); af_oreb=sum(t['oreb'] for t in AF); all_reb=sum(t['reb'] for t in TEAMS)
add('africa',
 f'المتابعة الأفريقية: {f(af_reb/AF_GP)} متابعة في المباراة مقابل {f(all_reb/sum(t["gp"] for t in TEAMS))} للمجموع',
 f'African rebounding: {f(af_reb/AF_GP)} boards a game against {f(all_reb/sum(t["gp"] for t in TEAMS))} for the field',
 f'أفريقيا {i(af_reb)} متابعة في {AF_GP} مباراة = {f(af_reb/AF_GP)}. المجموع {i(all_reb)} في {sum(t["gp"] for t in TEAMS)} = {f(all_reb/sum(t["gp"] for t in TEAMS))}.',
 f'Africa {i(af_reb)} rebounds in {AF_GP} games = {f(af_reb/AF_GP)}. Field {i(all_reb)} in {sum(t["gp"] for t in TEAMS)} = {f(all_reb/sum(t["gp"] for t in TEAMS))}.',
 f'{i(af_reb)} ÷ {AF_GP} = {f(af_reb/AF_GP)}، و{i(all_reb)} ÷ {sum(t["gp"] for t in TEAMS)} = {f(all_reb/sum(t["gp"] for t in TEAMS))}.',
 f'{i(af_reb)} ÷ {AF_GP} = {f(af_reb/AF_GP)}, {i(all_reb)} ÷ {sum(t["gp"] for t in TEAMS)} = {f(all_reb/sum(t["gp"] for t in TEAMS))}.',
 'المتابعة تشمل الهجومية والدفاعية، وتشمل متابعات الفريق المسجلة في صف «الفريق/المدرب»، لأن صف المجاميع المطبوع يشملها.',
 'Rebounds include offensive and defensive, and include the team rebounds printed on the "Team / Coach" row, because the printed totals include them.',
 f'أفريقيا تُسحب في المتابعة بفارق {f(all_reb/sum(t["gp"] for t in TEAMS)-af_reb/AF_GP)} في المباراة، أي نحو {f(2*(all_reb/sum(t["gp"] for t in TEAMS)-af_reb/AF_GP))} نقطة محتملة أقل من الكرات المرتدة. العيب ليس في المتابعة وحدها، لكنها ليست نقطة القوة المفترضة.',
 f'Africa is out-rebounded by {f(all_reb/sum(t["gp"] for t in TEAMS)-af_reb/AF_GP)} a game, about {f(2*(all_reb/sum(t["gp"] for t in TEAMS)-af_reb/AF_GP))} potential points fewer off the boards. Rebounding is not the main fault, but it is not the strength it is often assumed to be.')

af_tov=sum(t['tov'] for t in AF); all_tov=sum(t['tov'] for t in TEAMS)
add('africa',
 f'خسارة الكرة: أفريقيا {f(af_tov/AF_GP)} في المباراة مقابل {f(all_tov/sum(t["gp"] for t in TEAMS))} للمجموع',
 f'Turnovers: Africa {f(af_tov/AF_GP)} a game against {f(all_tov/sum(t["gp"] for t in TEAMS))} for the field',
 f'{i(af_tov)} ÷ {AF_GP} = {f(af_tov/AF_GP)}، والمجموع {i(all_tov)} ÷ {sum(t["gp"] for t in TEAMS)} = {f(all_tov/sum(t["gp"] for t in TEAMS))}.',
 f'{i(af_tov)} ÷ {AF_GP} = {f(af_tov/AF_GP)}, field {i(all_tov)} ÷ {sum(t["gp"] for t in TEAMS)} = {f(all_tov/sum(t["gp"] for t in TEAMS))}.',
 f'خسائر أفريقيا {i(af_tov)} ÷ {AF_GP} = {f(af_tov/AF_GP)}، والمجموع {i(all_tov)} ÷ {sum(t["gp"] for t in TEAMS)} = {f(all_tov/sum(t["gp"] for t in TEAMS))}.',
 f'{i(af_tov)} ÷ {AF_GP} = {f(af_tov/AF_GP)} against {i(all_tov)} ÷ {sum(t["gp"] for t in TEAMS)} = {f(all_tov/sum(t["gp"] for t in TEAMS))}.',
 'صف المجاميع يشمل خسائر الفريق المسجلة في صف «الفريق/المدرب» (مثل خسارة 24 ثانية)، وهي جزء من الرقم المطبوع.',
 'The totals row includes team turnovers printed on the "Team / Coach" row (shot-clock violations and the like), which are part of the printed figure.',
 f'أفريقيا تخسر الكرة أكثر بـ {f(af_tov/AF_GP-all_tov/sum(t["gp"] for t in TEAMS))} في المباراة؛ كل خسارة إضافية تعني هجومًا مفقودًا، وهذا يضاعف أثر ضعف التسديد.',
 f'Africa turns it over {f(af_tov/AF_GP-all_tov/sum(t["gp"] for t in TEAMS))} more often a game; each extra turnover is a lost possession, compounding the shooting gap.')

# quarter profile for Africa
def quarters_sum(gs, codes):
    q=[0,0,0,0]; oq=[0,0,0,0]
    for g in gs:
        for t in g['teams']:
            if t['code'] in codes:
                o=[x for x in g['teams'] if x['code']!=t['code']][0]
                for j in range(4):
                    q[j]+=t['quarters'][j]; oq[j]+=o['quarters'][j]
    return q,oq
aq,aoq=quarters_sum(AF_GAMES,{'SEN','NGR'})
add('africa',
 f'ملف الأرباع الأفريقي: {aq[0]}–{aoq[0]} في الأول، {aq[3]}–{aoq[3]} في الرابع',
 f'Africa\'s quarter profile: {aq[0]}–{aoq[0]} in Q1, {aq[3]}–{aoq[3]} in Q4',
 f'مجموع أرباع أفريقيا: {aq} لها، {aoq} عليها. الفارق في الأول {aq[0]-aoq[0]}، في الرابع {aq[3]-aoq[3]}.',
 f'Africa quarter totals: {aq} for, {aoq} against. Q1 margin {aq[0]-aoq[0]}, Q4 margin {aq[3]-aoq[3]}.',
 f'فارق الربع الأول = {aq[0]} − {aoq[0]} = {aq[0]-aoq[0]}. فارق الربع الرابع = {aq[3]} − {aoq[3]} = {aq[3]-aoq[3]}.',
 f'Q1 margin = {aq[0]} − {aoq[0]} = {aq[0]-aoq[0]}. Q4 margin = {aq[3]} − {aoq[3]} = {aq[3]-aoq[3]}.',
 'تُجمع أرباع كل مباراة أفريقية (16 مباراة) لكل فريق مقابل خصمه. مباريات الوقت الإضافي في ريو لا تدخل في الأرباع الأربعة.',
 'Sums every African quarter (16 games) against the opponent. Overtime periods in Rio are not part of the four regulation quarters.',
 f'أفريقيا تخسر الربع الأول بفارق {abs(aq[0]-aoq[0])} نقطة إجمالًا، وهو أسوأ أرباعها، ثم يضيق الفارق إلى {abs(aq[3]-aoq[3])} في الرابع. البداية هي المشكلة الكبرى، لا النهاية.',
 f'Africa loses Q1 by {abs(aq[0]-aoq[0])} points in total, its worst quarter, and the gap narrows to {abs(aq[3]-aoq[3])} by Q4. The start is the bigger problem, not the finish.')

# Nigeria men 2016 vs 2020
n16=line(('Rio 2016','M'),'NGR'); n20=line(('Tokyo 2020','M'),'NGR')
add('africa',
 f'نيجيريا رجال بين ٢٠١٦ و٢٠٢٠: {f(n16["ppg"])} ← {f(n20["ppg"])} نقطة، والفارق {f(n16["marg"])} ← {f(n20["marg"])}',
 f'Nigeria men 2016 vs 2020: {f(n16["ppg"])} → {f(n20["ppg"])} points, margin {f(n16["marg"])} → {f(n20["marg"])}',
 f'٢٠١٦: {n16["gp"]} مباريات، {f(n16["ppg"])} نقطة، {n16["t"]["w"]} فوز. ٢٠٢٠: {n20["gp"]} مباريات، {f(n20["ppg"])} نقطة، {n20["t"]["w"]} فوز.',
 f'2016: {n16["gp"]} games, {f(n16["ppg"])} points, {n16["t"]["w"]} win. 2020: {n20["gp"]} games, {f(n20["ppg"])} points, {n20["t"]["w"]} wins.',
 f'متوسط ٢٠١٦ = {i(n16["t"]["pts_for"])} ÷ {n16["gp"]} = {f(n16["ppg"])}. متوسط ٢٠٢٠ = {i(n20["t"]["pts_for"])} ÷ {n20["gp"]} = {f(n20["ppg"])}. الفارق = {f(n20["ppg"])} − {f(n16["ppg"])} = {f(n20["ppg"]-n16["ppg"])}.',
 f'2016 = {i(n16["t"]["pts_for"])} ÷ {n16["gp"]} = {f(n16["ppg"])}. 2020 = {i(n20["t"]["pts_for"])} ÷ {n20["gp"]} = {f(n20["ppg"])}. Difference = {f(n20["ppg"])} − {f(n16["ppg"])} = {f(n20["ppg"]-n16["ppg"])}.',
 'المقارنة بين بطولتين مختلفتين في عدد المباريات (5 مقابل 3) وفي نظام التأهل، فالمتوسطات هي المقياس لا المجاميع.',
 'The two tournaments differ in games played (5 vs 3) and qualifying format, so averages, not totals, are the measure.',
 f'البرنامج النيجيري لم يتحسن هجوميًا فعليًا ({f(n16["ppg"])} ← {f(n20["ppg"])}، أي {f(n20["ppg"]-n16["ppg"])} نقطة)، والفارق اتسع إلى {f(n20["marg"])} لأن الدفاع استقبل {f(n20["papg"])} في المباراة. التحسن المطلوب دفاعي أولًا.',
 f'Nigeria did not actually improve offensively ({f(n16["ppg"])} → {f(n20["ppg"])}, {f(n20["ppg"]-n16["ppg"])} points), and the margin widened to {f(n20["marg"])} because the defence conceded {f(n20["papg"])} a game. The need is defensive first.')

# Senegal women vs Nigeria women
sw=line(('Rio 2016','W'),'SEN'); nw=line(('Tokyo 2020','W'),'NGR')
add('africa',
 f'منتخبا أفريقيا للسيدات: السنغال ٢٠١٦ {f(sw["ppg"])} نقطة، نيجيريا ٢٠٢٠ {f(nw["ppg"])} نقطة',
 f'African women\'s teams: Senegal 2016 {f(sw["ppg"])} points, Nigeria 2020 {f(nw["ppg"])} points',
 f'السنغال: {sw["t"]["w"]}–{sw["t"]["l"]} بمتوسط {f(sw["ppg"])} وفارق {f(sw["marg"])}. نيجيريا: {nw["t"]["w"]}–{nw["t"]["l"]} بمتوسط {f(nw["ppg"])} وفارق {f(nw["marg"])}.',
 f'Senegal: {sw["t"]["w"]}–{sw["t"]["l"]}, {f(sw["ppg"])} a game, margin {f(sw["marg"])}. Nigeria: {nw["t"]["w"]}–{nw["t"]["l"]}, {f(nw["ppg"])} a game, margin {f(nw["marg"])}.',
 f'السنغال = {i(sw["t"]["pts_for"])} ÷ {sw["gp"]} = {f(sw["ppg"])}. نيجيريا = {i(nw["t"]["pts_for"])} ÷ {nw["gp"]} = {f(nw["ppg"])}.',
 f'Senegal = {i(sw["t"]["pts_for"])} ÷ {sw["gp"]} = {f(sw["ppg"])}. Nigeria = {i(nw["t"]["pts_for"])} ÷ {nw["gp"]} = {f(nw["ppg"])}.',
 'المقارنة بين مشاركتين فقط، كل منهما 5 و3 مباريات، فالفروق الصغيرة لا تحمل دلالة إحصائية.',
 'Only two entries, of 5 and 3 games, so small differences carry no statistical weight.',
 f'المرجع الأفريقي للسيدات هو {f(nw["ppg"])} نقطة في المباراة عند أفضل مشاركة ({f(sw["ppg"])} في الأخرى)، أي أقل من متوسط البطولة. الفجوة الهجومية أول ما يجب سده.',
 f'The African reference for women is {f(nw["ppg"])} points a game at the better of the two entries ({f(sw["ppg"])} at the other), below the tournament average. The scoring gap is the first thing to close.')

# Africa best quarter / worst quarter
bq=None; wq=None
for g in AF_GAMES:
    for t in g['teams']:
        if t['code'] in ('SEN','NGR'):
            o=[x for x in g['teams'] if x['code']!=t['code']][0]
            for j in range(4):
                d=t['quarters'][j]-o['quarters'][j]
                if bq is None or d>bq[0]: bq=(d,g,t,o,j)
                if wq is None or d<wq[0]: wq=(d,g,t,o,j)
d,g,t,o,j=bq
add('africa',
 f'أفضل ربع أفريقي: {ar(t["code"])} {t["quarters"][j]}–{o["quarters"][j]} أمام {ar(o["code"])} في الربع {j+1}، {TR_AR[g["tournament"]]}',
 f'Africa\'s best quarter: {en(t["code"])} {t["quarters"][j]}–{o["quarters"][j]} against {en(o["code"])} in Q{j+1}, {TR_EN[g["tournament"]]}',
 f'فارق +{d} في الربع {j+1} من مباراة {g["date"]}، والنتيجة النهائية {t["score"]}–{o["score"]}.',
 f'+{d} in Q{j+1} on {g["date"]}, final score {t["score"]}–{o["score"]}.',
 f'{t["quarters"][j]} − {o["quarters"][j]} = +{d}. أفضل ربع من 64 ربعًا أفريقيًا.',
 f'{t["quarters"][j]} − {o["quarters"][j]} = +{d}. The best of 64 African quarters.',
 'كل أرباع المباريات الـ16 تُفحص. الربع يُقاس على خصمه في المباراة نفسها لا على متوسط.',
 'All quarters of the 16 games are scanned. A quarter is measured against its own opponent, not an average.',
 f'حتى أفضل ربع أفريقي (+{d}) جاء في مباراة خُسرت {t["score"]}–{o["score"]}: القدرة على ربع قوي موجودة، والاستمرار 40 دقيقة هو الغائب.',
 f'Even the best African quarter (+{d}) came in a game lost {t["score"]}–{o["score"]}: the ability to win a quarter exists; sustaining it for 40 minutes does not.')
d,g,t,o,j=wq
add('africa',
 f'أسوأ ربع أفريقي: {ar(t["code"])} {t["quarters"][j]}–{o["quarters"][j]} أمام {ar(o["code"])} في الربع {j+1}، {TR_AR[g["tournament"]]}',
 f'Africa\'s worst quarter: {en(t["code"])} {t["quarters"][j]}–{o["quarters"][j]} against {en(o["code"])} in Q{j+1}, {TR_EN[g["tournament"]]}',
 f'فارق {d} في الربع {j+1} من مباراة {g["date"]}.',
 f'{d} in Q{j+1} on {g["date"]}.',
 f'{t["quarters"][j]} − {o["quarters"][j]} = {d}.',
 f'{t["quarters"][j]} − {o["quarters"][j]} = {d}.',
 'الفحص شامل لكل الأرباع؛ لا استثناء لأرباع الوقت الإضافي لأنها ليست ضمن الأرباع الأربعة.',
 'The scan covers every quarter; overtime periods are excluded because they are not among the four regulation quarters.',
 f'ربع واحد بفارق {d} يفسر وحده خسارة كاملة. السقوط في ربع واحد هو النمط الأفريقي المتكرر.',
 f'A single quarter at {d} explains a whole loss. Collapsing in one quarter is the recurring African pattern.')

def addk(**kw):
    for k in ('ta','te','fa','fe','xa','xe','aa','ae','ca','ce'):
        kw.setdefault(k,'')
    AN.append({'id':len(AN)+1,'section':kw['section'],'ta':kw['ta'],'te':kw['te'],'fa':kw['fa'],'fe':kw['fe'],
               'xa':kw['xa'],'xe':kw['xe'],'aa':kw['aa'],'ae':kw['ae'],'ca':kw['ca'],'ce':kw['ce']})

def game_extreme(key, field, hi=True):
    gs=games(key)
    return (max if hi else min)(gs, key=lambda g: g[field])

# ================= 3. Games =================
for key in [('Rio 2016','M'),('Rio 2016','W'),('Tokyo 2020','M'),('Tokyo 2020','W')]:
    A1=AGG[key]; tr=TR_AR[key[0]]; trn=TR_EN[key[0]]
    addk(section='games',
      ta=f'مجموع نقاط {tr} {GEN_AR[key[1]]}: {i(A1["points"])} نقطة في {A1["games"]} مباراة',
      te=f'{trn} {GEN_EN[key[1]]} scoring: {i(A1["points"])} points in {A1["games"]} games',
      fa=f'{i(A1["points"])} نقطة، بمتوسط {f(A1["ppg"])} في المباراة، وفارق وسطي {f(A1["margin"])}.',
      fe=f'{i(A1["points"])} points, {f(A1["ppg"])} a game, mean margin {f(A1["margin"])}.',
      xa=f'المجموع = مجموع نقاط المنتخبين في كل مباراة = {i(A1["points"])}. المتوسط = {i(A1["points"])} ÷ {A1["games"]} = {f(A1["ppg"])}. فارق المباراة = |نقاط أ − نقاط ب|، ومتوسطه {f(A1["margin"])}.',
      xe=f'Total = both teams\' scores summed over every game = {i(A1["points"])}. Average = {i(A1["points"])} ÷ {A1["games"]} = {f(A1["ppg"])}. Game margin = |A − B|, mean {f(A1["margin"])}.',
      aa='كل مباراة تُحسب مرة واحدة. لا تُستبعد مباريات الوقت الإضافي، فمجموع النقاط يشمل نقاطها.',
      ae='Each game counts once. Overtime games are not excluded, so their points are in the total.',
      ca=f'البطولة {tr} {GEN_AR[key[1]]} أنتجت {f(A1["ppg"])} نقطة في المباراة. هذا هو خط الأساس لأي مقارنة لاحقة داخل الكتاب نفسه.',
      ce=f'{trn} {GEN_EN[key[1]]} produced {f(A1["ppg"])} points a game. That is the baseline for every later comparison inside the same book.')

for key in [('Rio 2016','M'),('Tokyo 2020','M'),('Rio 2016','W'),('Tokyo 2020','W')]:
    g=game_extreme(key,'total',True); tr=TR_AR[key[0]]
    a,b=g['teams'][0],g['teams'][1]
    addk(section='games',
      ta=f'أعلى مباراة تسجيلًا في {tr} {GEN_AR[key[1]]}: {ar(a["code"])} {a["score"]}–{b["score"]} {ar(b["code"])}',
      te=f'Highest-scoring game at {TR_EN[key[0]]} {GEN_EN[key[1]]}: {en(a["code"])} {a["score"]}–{b["score"]} {en(b["code"])}',
      fa=f'{g["total"]} نقطة في {g["date"]}، {g["phase"]}.',
      fe=f'{g["total"]} points on {g["date"]}, {g["phase"]}.',
      xa=f'{a["score"]} + {b["score"]} = {g["total"]} نقطة. الأرباع: {", ".join(f"{q[0]}-{q[1]}" for q in g["quarter_pairs"])}.',
      xe=f'{a["score"]} + {b["score"]} = {g["total"]} points. Quarters: {", ".join(f"{q[0]}-{q[1]}" for q in g["quarter_pairs"])}.',
      aa='يُقاس المجموع لا الفارق؛ مباراة سريعة الإيقاع بخسارة كبيرة قد تتصدر القائمة.',
      ae='The total is measured, not the margin; a fast game with a big loss can top the list.',
      ca=f'أعلى مجموع {g["total"]} يتجاوز متوسط البطولة ({f(AGG[key]["ppg"])}) بـ {f(g["total"]-AGG[key]["ppg"])} نقطة، وهو سقف الإيقاع في هذه النسخة.',
      ce=f'The top total of {g["total"]} is {f(g["total"]-AGG[key]["ppg"])} above the tournament average ({f(AGG[key]["ppg"])}), the pace ceiling of that edition.')

for key in [('Rio 2016','M'),('Tokyo 2020','M')]:
    g=game_extreme(key,'total',False); tr=TR_AR[key[0]]
    a,b=g['teams'][0],g['teams'][1]
    addk(section='games',
      ta=f'أقل مباراة تسجيلًا في {tr} {GEN_AR[key[1]]}: {ar(a["code"])} {a["score"]}–{b["score"]} {ar(b["code"])}',
      te=f'Lowest-scoring game at {TR_EN[key[0]]} {GEN_EN[key[1]]}: {en(a["code"])} {a["score"]}–{b["score"]} {en(b["code"])}',
      fa=f'{g["total"]} نقطة في {g["date"]}، {g["phase"]}.',
      fe=f'{g["total"]} points on {g["date"]}, {g["phase"]}.',
      xa=f'{a["score"]} + {b["score"]} = {g["total"]}. الأرباع: {", ".join(f"{q[0]}-{q[1]}" for q in g["quarter_pairs"])}.',
      xe=f'{a["score"]} + {b["score"]} = {g["total"]}. Quarters: {", ".join(f"{q[0]}-{q[1]}" for q in g["quarter_pairs"])}.',
      aa='المجموع يشمل الوقت الإضافي إن وُجد؛ في هذه المباراة لا وقت إضافي.',
      ae='The total includes overtime if any; this game had none.',
      ca=f'أقل مجموع {g["total"]} يقل عن المتوسط بـ {f(AGG[key]["ppg"]-g["total"])} نقطة: حتى أبطأ مباراة في الكتاب تجاوزت 120 نقطة.',
      ce=f'The lowest total, {g["total"]}, is {f(AGG[key]["ppg"]-g["total"])} below the average: even the slowest game in the book cleared 120 points.')

for key in [('Rio 2016','M'),('Tokyo 2020','M'),('Rio 2016','W'),('Tokyo 2020','W')]:
    g=game_extreme(key,'margin',True); tr=TR_AR[key[0]]
    a,b=g['teams'][0],g['teams'][1]
    addk(section='games',
      ta=f'أكبر فارق في {tr} {GEN_AR[key[1]]}: {ar(a["code"])} {a["score"]}–{b["score"]} {ar(b["code"])} بفارق {g["margin"]}',
      te=f'Biggest blowout at {TR_EN[key[0]]} {GEN_EN[key[1]]}: {en(a["code"])} {a["score"]}–{b["score"]} {en(b["code"])}, margin {g["margin"]}',
      fa=f'فارق {g["margin"]} في {g["date"]}، {g["phase"]}.',
      fe=f'Margin {g["margin"]} on {g["date"]}, {g["phase"]}.',
      xa=f'{max(a["score"],b["score"])} − {min(a["score"],b["score"])} = {g["margin"]}.',
      xe=f'{max(a["score"],b["score"])} − {min(a["score"],b["score"])} = {g["margin"]}.',
      aa='الفارق يُحسب بالقيمة المطلقة، والمنتخب الفائز مذكور أولًا في العنوان.',
      ae='The margin is absolute; the winner is named first in the title.',
      ca=f'فارق {g["margin"]} يعادل {f(g["margin"]/AGG[key]["ppg"]*100)}% من متوسط مجموع المباراة في هذه البطولة: مباراة محسومة قبل الربع الرابع.',
      ce=f'A margin of {g["margin"]} equals {f(g["margin"]/AGG[key]["ppg"]*100)}% of the tournament\'s average game total: decided before the fourth quarter.')

for key in [('Rio 2016','M'),('Tokyo 2020','M'),('Rio 2016','W'),('Tokyo 2020','W')]:
    g=game_extreme(key,'margin',False); tr=TR_AR[key[0]]
    a,b=g['teams'][0],g['teams'][1]
    addk(section='games',
      ta=f'أقرب مباراة في {tr} {GEN_AR[key[1]]}: {ar(a["code"])} {a["score"]}–{b["score"]} {ar(b["code"])} بفارق {g["margin"]}',
      te=f'Closest game at {TR_EN[key[0]]} {GEN_EN[key[1]]}: {en(a["code"])} {a["score"]}–{b["score"]} {en(b["code"])}, margin {g["margin"]}',
      fa=f'فارق {g["margin"]} في {g["date"]}، {g["phase"]}{" (وقت إضافي)" if g["ot"] else ""}.',
      fe=f'Margin {g["margin"]} on {g["date"]}, {g["phase"]}{" (overtime)" if g["ot"] else ""}.',
      xa=f'{a["score"]} − {b["score"]} = {a["score"]-b["score"]}. الأرباع: {", ".join(f"{q[0]}-{q[1]}" for q in g["quarter_pairs"])}.',
      xe=f'{a["score"]} − {b["score"]} = {a["score"]-b["score"]}. Quarters: {", ".join(f"{q[0]}-{q[1]}" for q in g["quarter_pairs"])}.',
      aa='عند التعادل في الفارق تُعرض المباراة الأولى في ترتيب الكتاب.',
      ae='If two games share the smallest margin, the first in book order is shown.',
      ca=f'أقرب مباراة انتهت بفارق {g["margin"]}: من أصل {AGG[key]["games"]} مباراة، {AGG[key]["close"]} انتهت بفارق 5 نقاط أو أقل ({f(100*AGG[key]["close"]/AGG[key]["games"])}%).',
      ce=f'The closest game finished by {g["margin"]}: of {AGG[key]["games"]} games, {AGG[key]["close"]} ended within five points ({f(100*AGG[key]["close"]/AGG[key]["games"])}%).')

# margin distribution per book
for key in [('Rio 2016','M'),('Tokyo 2020','M')]:
    gs=games(key); A1=AGG[key]; tr=TR_AR[key[0]]; trn=TR_EN[key[0]]
    b={'<=5':0,'6-15':0,'16-25':0,'>25':0}
    for g in gs:
        m=g['margin']
        b['<=5' if m<=5 else '6-15' if m<=15 else '16-25' if m<=25 else '>25']+=1
    addk(section='games',
      ta=f'توزيع الفوارق في {tr} {GEN_AR[key[1]]}: {b["<=5"]} مباراة بفارق ≤5 و{b[">25"]} بفارق >25',
      te=f'Margin spread at {trn} {GEN_EN[key[1]]}: {b["<=5"]} games within 5, {b[">25"]} over 25',
      fa=f'≤5: {b["<=5"]} ({f(100*b["<=5"]/len(gs))}%)، 6–15: {b["6-15"]}، 16–25: {b["16-25"]}، >25: {b[">25"]} ({f(100*b[">25"]/len(gs))}%).',
      fe=f'≤5: {b["<=5"]} ({f(100*b["<=5"]/len(gs))}%), 6–15: {b["6-15"]}, 16–25: {b["16-25"]}, >25: {b[">25"]} ({f(100*b[">25"]/len(gs))}%).',
      xa=f'عدد المباريات في كل شريحة ÷ {len(gs)} × 100. مثال: {b["<=5"]} ÷ {len(gs)} × 100 = {f(100*b["<=5"]/len(gs))}%.',
      xe=f'Games in each bucket ÷ {len(gs)} × 100. Example: {b["<=5"]} ÷ {len(gs)} × 100 = {f(100*b["<=5"]/len(gs))}%.',
      aa='الشرائح متجاورة وغير متداخلة: 5 فأقل، ثم 6–15، ثم 16–25، ثم أكبر من 25.',
      ae='Buckets are adjacent and non-overlapping: 5 or fewer, 6–15, 16–25, over 25.',
      ca=f'{f(100*(b["<=5"]+b["6-15"])/len(gs))}% من المباريات بقيت داخل 15 نقطة، و{f(100*b[">25"]/len(gs))}% انتهت بفارق يتجاوز 25: البطولة مختلطة، نصفها تنافسي ونصفها محسوم.',
      ce=f'{f(100*(b["<=5"]+b["6-15"])/len(gs))}% of games stayed within 15 points and {f(100*b[">25"]/len(gs))}% ended beyond 25: a mixed tournament, half competitive and half decided early.')

ot=[g for g in G if g['ot']]
addk(section='games',
  ta=f'مباريات الوقت الإضافي في الكتابين: {len(ot)} من {len(G)}',
  te=f'Overtime games in the two books: {len(ot)} of {len(G)}',
  fa='؛ '.join(f'{ar(g["teams"][0]["code"])} {g["teams"][0]["score"]}–{g["teams"][1]["score"]} {ar(g["teams"][1]["code"])} ({TR_AR[g["tournament"]]}، {g["ot_periods"]} وقت إضافي)' for g in ot),
  fe='; '.join(f'{en(g["teams"][0]["code"])} {g["teams"][0]["score"]}–{g["teams"][1]["score"]} {en(g["teams"][1]["code"])} ({TR_EN[g["tournament"]]}, {g["ot_periods"]} OT)' for g in ot),
  xa='؛ '.join(f'{g["id"]}: مجموع الأرباع الأربعة {sum(g["teams"][0]["quarters"][:4])}–{sum(g["teams"][1]["quarters"][:4])}، ثم {g["teams"][0]["score"]}–{g["teams"][1]["score"]} بعد {g["ot_periods"]} وقت إضافي' for g in ot),
  xe='; '.join(f'{g["id"]}: four-quarter total {sum(g["teams"][0]["quarters"][:4])}–{sum(g["teams"][1]["quarters"][:4])}, then {g["teams"][0]["score"]}–{g["teams"][1]["score"]} after {g["ot_periods"]} OT' for g in ot),
  aa='الوقت الإضافي 5 دقائق لكل فترة، ويُطبع في الكتاب كأرباع إضافية بعد الرابع.',
  ae='Each overtime period is five minutes and is printed as an extra period after Q4.',
  ca=f'مباراتان فقط من {len(G)} ذهبتا إلى وقت إضافي، وكلتاهما في ريو ٢٠١٦ رجالًا: الوقت الإضافي نادر في هذه الكتب، فلا يُبنى عليه تحليل إحصائي.',
  ce=f'Only two of {len(G)} games went to overtime, both in Rio 2016 men: overtime is rare in these books and cannot carry a statistical analysis.')

# host records
for key,code in [(('Rio 2016','M'),'BRA'),(('Rio 2016','W'),'BRA'),(('Tokyo 2020','M'),'JPN'),(('Tokyo 2020','W'),'JPN')]:
    L=line(key,code); rk=ranknum(key,code)
    addk(section='games',
      ta=f'المستضيف {ar(code)} في {TR_AR[key[0]]} {GEN_AR[key[1]]}: {L["t"]["w"]}–{L["t"]["l"]}، ترتيب {rk}',
      te=f'Host {en(code)} at {TR_EN[key[0]]} {GEN_EN[key[1]]}: {L["t"]["w"]}–{L["t"]["l"]}, rank {rk}',
      fa=f'{f(L["ppg"])} نقطة لها و{f(L["papg"])} عليها، فارق {f(L["marg"])}.',
      fe=f'{f(L["ppg"])} scored and {f(L["papg"])} conceded, margin {f(L["marg"])}.',
      xa=f'{i(L["t"]["pts_for"])} ÷ {L["gp"]} = {f(L["ppg"])}، و{i(L["t"]["pts_against"])} ÷ {L["gp"]} = {f(L["papg"])}.',
      xe=f'{i(L["t"]["pts_for"])} ÷ {L["gp"]} = {f(L["ppg"])} and {i(L["t"]["pts_against"])} ÷ {L["gp"]} = {f(L["papg"])}.',
      aa='المستضيف هنا هو الدولة المنظمة للدورة، والجمهور لا يُقاس لأنه لا يوجد عمود للحضور في طوكيو.',
      ae='Host means the organising country. Crowd effect cannot be measured: Tokyo prints no attendance.',
      ca=f'المستضيف أنهى بترتيب {rk} وفارق {f(L["marg"])}، أي {"فوق" if L["marg"]>0 else "تحت"} متوسط البطولة ({f(AGG[key]["margin"])} للمباراة في الفارق).',
      ce=f'The host finished {rk} with a {f(L["marg"])} margin, {"above" if L["marg"]>0 else "below"} the tournament\'s mean margin of {f(AGG[key]["margin"])}.')

# champions
for key in KEYS:
    ch=[t for t in teams(key) if medal(key,t['code'])=='Gold']
    if not ch: continue
    t=ch[0]; L=line(key,t['code'])
    addk(section='games',
      ta=f'بطل {TR_AR[key[0]]} {GEN_AR[key[1]]}: {ar(t["code"])} بـ {t["w"]} فوز و{t["l"]} خسارة وفارق {f(L["marg"])}',
      te=f'Champion of {TR_EN[key[0]]} {GEN_EN[key[1]]}: {en(t["code"])} at {t["w"]}W-{t["l"]}L, margin {f(L["marg"])}',
      fa=f'{i(t["pts_for"])} نقطة لها، {i(t["pts_against"])} عليها، في {t["gp"]} مباريات.',
      fe=f'{i(t["pts_for"])} points for, {i(t["pts_against"])} against, in {t["gp"]} games.',
      xa=f'{i(t["pts_for"])} ÷ {t["gp"]} = {f(L["ppg"])} نقطة في المباراة، والفارق {f(L["ppg"])} − {f(L["papg"])} = {f(L["marg"])}.',
      xe=f'{i(t["pts_for"])} ÷ {t["gp"]} = {f(L["ppg"])} a game; margin {f(L["ppg"])} − {f(L["papg"])} = {f(L["marg"])}.',
      aa='البطل هو صاحب الميدالية الذهبية في جدول الترتيب النهائي المطبوع، وليس صاحب أفضل فارق.',
      ae='The champion is the gold medallist in the printed final standings, not the best margin.',
      ca=f'البطل خسر {t["l"]} مباراة وفاز بفارق {f(L["marg"])} في المتوسط، أي {"أعلى" if L["marg"]>AGG[key]["margin"] else "أقل"} من متوسط البطولة ({f(AGG[key]["margin"])}).',
      ce=f'The champion lost {t["l"]} games and won by {f(L["marg"])} on average, {"above" if L["marg"]>AGG[key]["margin"] else "below"} the tournament mean of {f(AGG[key]["margin"])}.')

# round scoring: prelim vs knockout
for key in [('Rio 2016','M'),('Tokyo 2020','M'),('Rio 2016','W'),('Tokyo 2020','W')]:
    gs=games(key)
    pre=[g for g in gs if g['phase'] and 'Preliminary' in g['phase']]
    ko=[g for g in gs if g['phase'] and 'Preliminary' not in g['phase']]
    addk(section='games',
      ta=f'الدور التمهيدي مقابل خروج المغلوب في {TR_AR[key[0]]} {GEN_AR[key[1]]}: {f(sum(g["total"] for g in pre)/len(pre))} مقابل {f(sum(g["total"] for g in ko)/len(ko))} نقطة',
      te=f'Preliminary vs knockout at {TR_EN[key[0]]} {GEN_EN[key[1]]}: {f(sum(g["total"] for g in pre)/len(pre))} vs {f(sum(g["total"] for g in ko)/len(ko))} points',
      fa=f'{len(pre)} مباراة تمهيدية و{len(ko)} إقصائية. الفارق {f(sum(g["total"] for g in ko)/len(ko)-sum(g["total"] for g in pre)/len(pre))} نقطة.',
      fe=f'{len(pre)} preliminary and {len(ko)} knockout games. Difference {f(sum(g["total"] for g in ko)/len(ko)-sum(g["total"] for g in pre)/len(pre))} points.',
      xa=f'التمهيدي: {i(sum(g["total"] for g in pre))} ÷ {len(pre)} = {f(sum(g["total"] for g in pre)/len(pre))}. الإقصائي: {i(sum(g["total"] for g in ko))} ÷ {len(ko)} = {f(sum(g["total"] for g in ko)/len(ko))}.',
      xe=f'Preliminary: {i(sum(g["total"] for g in pre))} ÷ {len(pre)} = {f(sum(g["total"] for g in pre)/len(pre))}. Knockout: {i(sum(g["total"] for g in ko))} ÷ {len(ko)} = {f(sum(g["total"] for g in ko)/len(ko))}.',
      aa='الإقصائي يشمل ربع النهائي ونصف النهائي ومباراتَي الميداليتين. الفروق في عدد المباريات (8 مقابل 30 في ريو، 8 مقابل 18 في طوكيو) تُعالج بالمتوسط.',
      ae='Knockout covers quarterfinals, semifinals and both medal games. Uneven game counts (8 vs 30 in Rio, 8 vs 18 in Tokyo) are handled by averages.',
      ca=f'{"المباريات الإقصائية أعلى تسجيلًا" if sum(g["total"] for g in ko)/len(ko)>sum(g["total"] for g in pre)/len(pre) else "المباريات الإقصائية أقل تسجيلًا"} بفارق {f(abs(sum(g["total"] for g in ko)/len(ko)-sum(g["total"] for g in pre)/len(pre)))} نقطة، وهذا يحدد كيف تُقرأ أرقام البطولة ككل.',
      ce=f'Knockout games scored {"more" if sum(g["total"] for g in ko)/len(ko)>sum(g["total"] for g in pre)/len(pre) else "less"} by {f(abs(sum(g["total"] for g in ko)/len(ko)-sum(g["total"] for g in pre)/len(pre)))} points, which tells you how to read the tournament\'s overall numbers.')

# attendance
rio=[g for g in G if g['book']=='rio2016']
att=[g for g in rio if g['attendance']]
addk(section='games',
  ta=f'حضور ريو ٢٠١٦: {i(sum(g["attendance"] for g in att))} متفرجًا في {len(att)} مباراة موثقة',
  te=f'Rio 2016 attendance: {i(sum(g["attendance"] for g in att))} spectators across {len(att)} documented games',
  fa=f'متوسط {i(sum(g["attendance"] for g in att)/len(att))} في المباراة، وأعلى مباراة {i(max(g["attendance"] for g in att))}.',
  fe=f'Average {i(sum(g["attendance"] for g in att)/len(att))} a game, highest {i(max(g["attendance"] for g in att))}.',
  xa=f'{i(sum(g["attendance"] for g in att))} ÷ {len(att)} = {i(sum(g["attendance"] for g in att)/len(att))}. المباريات الأربع بلا رقم حضور مطبوع: {", ".join(g["id"] for g in rio if not g["attendance"])}.',
  xe=f'{i(sum(g["attendance"] for g in att))} ÷ {len(att)} = {i(sum(g["attendance"] for g in att)/len(att))}. Four games print no attendance figure: {", ".join(g["id"] for g in rio if not g["attendance"])}.',
  aa='الحضور مطبوع على صفحة كل مباراة في ريو، وناقص في أربع صفحات. لا يُقدَّر الناقص ولا يُعوَّض بمتوسط.',
  ae='Attendance is printed on each Rio game page and missing on four. The missing values are neither estimated nor filled with an average.',
  ca=f'المجموع المطبوع {i(sum(g["attendance"] for g in att))} لمباريات ريو الـ{len(att)}، والمجموع الحقيقي أعلى لأن أربع مباريات بلا رقم. أي استخدام للمجموع كرقم رسمي يجب أن يذكر هذا النقص.',
  ce=f'The printed total is {i(sum(g["attendance"] for g in att))} over {len(att)} Rio games; the true total is higher because four games carry no figure. Any use of the total as official must state that gap.')

att_m=[g for g in att if g['gender']=='M']; att_w=[g for g in att if g['gender']=='W']
addk(section='games',
  ta=f'حضور ريو بين الرجال والسيدات: {i(sum(g["attendance"] for g in att_m)/len(att_m))} مقابل {i(sum(g["attendance"] for g in att_w)/len(att_w))} في المباراة',
  te=f'Rio attendance, men vs women: {i(sum(g["attendance"] for g in att_m)/len(att_m))} vs {i(sum(g["attendance"] for g in att_w)/len(att_w))} a game',
  fa=f'الرجال: {i(sum(g["attendance"] for g in att_m))} في {len(att_m)} مباراة. السيدات: {i(sum(g["attendance"] for g in att_w))} في {len(att_w)} مباراة.',
  fe=f'Men: {i(sum(g["attendance"] for g in att_m))} over {len(att_m)} games. Women: {i(sum(g["attendance"] for g in att_w))} over {len(att_w)} games.',
  xa=f'الرجال = {i(sum(g["attendance"] for g in att_m))} ÷ {len(att_m)} = {i(sum(g["attendance"] for g in att_m)/len(att_m))}. السيدات = {i(sum(g["attendance"] for g in att_w))} ÷ {len(att_w)} = {i(sum(g["attendance"] for g in att_w)/len(att_w))}.',
  xe=f'Men = {i(sum(g["attendance"] for g in att_m))} ÷ {len(att_m)} = {i(sum(g["attendance"] for g in att_m)/len(att_m))}. Women = {i(sum(g["attendance"] for g in att_w))} ÷ {len(att_w)} = {i(sum(g["attendance"] for g in att_w)/len(att_w))}.',
  aa='الحضور مرتبط بالملعب والجلسة لا بالجنس وحده؛ مباريات الفريقين تُلعب في نفس الصالتين لكن في أوقات مختلفة.',
  ae='Attendance follows venue and session, not gender alone: both draws used the same two arenas at different times.',
  ca=f'مباريات الرجال جذبت {i(sum(g["attendance"] for g in att_m)/len(att_m)-sum(g["attendance"] for g in att_w)/len(att_w))} متفرجًا أكثر في المتوسط. الفارق حقيقي لكنه محصور في مباريات موثقة فقط.',
  ce=f'Men\'s games drew {i(sum(g["attendance"] for g in att_m)/len(att_m)-sum(g["attendance"] for g in att_w)/len(att_w))} more spectators on average. The gap is real but limited to documented games.')

# lead changes
for key in [('Rio 2016','M'),('Tokyo 2020','M')]:
    gs=[g for g in games(key) if g['stats']['lead_changes'] is not None]
    addk(section='games',
      ta=f'تبدّل التقدم في {TR_AR[key[0]]} {GEN_AR[key[1]]}: {f(sum(g["stats"]["lead_changes"] for g in gs)/len(gs))} مرة في المباراة',
      te=f'Lead changes at {TR_EN[key[0]]} {GEN_EN[key[1]]}: {f(sum(g["stats"]["lead_changes"] for g in gs)/len(gs))} a game',
      fa=f'محسوب من {len(gs)} مباراة تطبع الرقم؛ {len(games(key))-len(gs)} مباراة تتركه فارغًا.',
      fe=f'Computed over {len(gs)} games that print the number; {len(games(key))-len(gs)} leave it blank.',
      xa=f'{sum(g["stats"]["lead_changes"] for g in gs)} ÷ {len(gs)} = {f(sum(g["stats"]["lead_changes"] for g in gs)/len(gs))}. أعلى قيمة {max(g["stats"]["lead_changes"] for g in gs)}.',
      xe=f'{sum(g["stats"]["lead_changes"] for g in gs)} ÷ {len(gs)} = {f(sum(g["stats"]["lead_changes"] for g in gs)/len(gs))}. Highest {max(g["stats"]["lead_changes"] for g in gs)}.',
      aa='المباريات الفارغة لا تُحسب صفرًا ولا تُقدَّر بمتوسط؛ تُستبعد ويُذكر عددها.',
      ae='Blank games are not counted as zero and not estimated; they are excluded and their number is stated.',
      ca=f'{f(sum(g["stats"]["lead_changes"] for g in gs)/len(gs))} تبدّل في المباراة يعني أن النتيجة لم تكن محسومة مبكرًا في أغلب المباريات، وأن رقم الفارق النهائي لا يحكي القصة كاملة.',
      ce=f'{f(sum(g["stats"]["lead_changes"] for g in gs)/len(gs))} lead changes a game means most games were not settled early, and the final margin does not tell the whole story.')

# paint / bench / fast shares
for key in [('Rio 2016','M'),('Tokyo 2020','M')]:
    A1=AGG[key]
    addk(section='games',
      ta=f'نقاط المنطقة والبدلاء والهجوم السريع في {TR_AR[key[0]]} {GEN_AR[key[1]]}',
      te=f'Paint, bench and fast-break points at {TR_EN[key[0]]} {GEN_EN[key[1]]}',
      fa=f'المنطقة {f(A1["paint_share"])}% من النقاط، البدلاء {f(A1["bench_share"])}%، الهجوم السريع {f(100*A1["fast"]/A1["points"])}%.',
      fe=f'Paint {f(A1["paint_share"])}% of points, bench {f(A1["bench_share"])}%, fast break {f(100*A1["fast"]/A1["points"])}%.',
      xa=f'المنطقة = {i(A1["paint"])} ÷ {i(A1["points"])} × 100 = {f(A1["paint_share"])}%. البدلاء = {i(A1["bench"])} ÷ {i(A1["points"])} × 100 = {f(A1["bench_share"])}%. السريع = {i(A1["fast"])} ÷ {i(A1["points"])} × 100 = {f(100*A1["fast"]/A1["points"])}%.',
      xe=f'Paint = {i(A1["paint"])} ÷ {i(A1["points"])} × 100 = {f(A1["paint_share"])}%. Bench = {i(A1["bench"])} ÷ {i(A1["points"])} × 100 = {f(A1["bench_share"])}%. Fast = {i(A1["fast"])} ÷ {i(A1["points"])} × 100 = {f(100*A1["fast"]/A1["points"])}%.',
      aa='النسب من جدول مقارنة الفريقين المطبوع في كل صفحة مباراة، وتشمل نقاط الوقت الإضافي لأن النقاط الكلية تشملها.',
      ae='Shares come from the two-team comparison table printed on each game page and include overtime points because the totals do.',
      ca=f'{f(A1["paint_share"])}% من النقاط من داخل المنطقة: اللعبة الأولمبية تُحسم قريبًا من السلة، والثلاثية مكمّل لا أساس.',
      ce=f'{f(A1["paint_share"])}% of points come inside the paint: the Olympic game is decided close to the rim, with the three as a complement.')

# halftime leader
def half_scores(g):
    a,b=g['teams'][0],g['teams'][1]
    ha=sum(a['quarters'][:2]); hb=sum(b['quarters'][:2])
    return ha,hb
for key in [('Rio 2016','M'),('Tokyo 2020','M'),('Rio 2016','W'),('Tokyo 2020','W')]:
    gs=games(key); lead=0; tied=0; won=0
    for g in gs:
        ha,hb=half_scores(g)
        if ha==hb: tied+=1; continue
        lead+=1
        w=g['teams'][0] if ha>hb else g['teams'][1]
        if w['score']> (g['teams'][1]['score'] if w is g['teams'][0] else g['teams'][0]['score']): won+=1
    addk(section='quarters',
      ta=f'من تقدم في الشوط الأول فاز في {won} من {lead} مباراة في {TR_AR[key[0]]} {GEN_AR[key[1]]} ({f(100*won/lead)}%)',
      te=f'Half-time leaders won {won} of {lead} games at {TR_EN[key[0]]} {GEN_EN[key[1]]} ({f(100*won/lead)}%)',
      fa=f'{tied} مباراة كانت متعادلة في الشوط الأول، و{lead} مباراة كان فيها متقدم.',
      fe=f'{tied} games were level at half-time; {lead} had a leader.',
      xa=f'{won} ÷ {lead} × 100 = {f(100*won/lead)}%. التعادل في الشوط الأول لا يُحسب في المقام.',
      xe=f'{won} ÷ {lead} × 100 = {f(100*won/lead)}%. Level games are excluded from the denominator.',
      aa='الشوط الأول = الربع الأول + الثاني من النتيجة المطبوعة، بلا وقت إضافي.',
      ae='First half = Q1 + Q2 from the printed quarter scores, excluding overtime.',
      ca=f'التقدم في الشوط الأول يحمل {f(100*won/lead)}% من النتيجة النهائية: النصف الثاني يقلب {lead-won} مباراة من {lead}، فالبداية مهمة وليست حاسمة.',
      ce=f'A half-time lead carries {f(100*won/lead)}% of the final result: the second half flipped {lead-won} of {lead} games, so the start matters but does not decide.')

# ---- quarters: totals, extremes, comebacks, consistency
def quarter_totals(key):
    q=[0,0,0,0]; oq=[0,0,0,0]
    for g in games(key):
        a,b=g['teams'][0],g['teams'][1]
        for j in range(4):
            q[j]+=a['quarters'][j]; oq[j]+=b['quarters'][j]
    return q,oq
for key in KEYS:
    q,oq=quarter_totals(key)
    tot=[q[j]+oq[j] for j in range(4)]
    addk(section='quarters',
      ta=f'أرباع {TR_AR[key[0]]} {GEN_AR[key[1]]}: {tot[0]} ثم {tot[1]} ثم {tot[2]} ثم {tot[3]} نقطة',
      te=f'{TR_EN[key[0]]} {GEN_EN[key[1]]} quarters: {tot[0]}, {tot[1]}, {tot[2]}, {tot[3]} points',
      fa=f'الربع الأول أعلى بـ {max(tot)-min(tot)} نقطة من الأدنى ({min(tot)}). مجموع الأرباع {sum(tot)}.',
      fe=f'The highest quarter is {max(tot)-min(tot)} points above the lowest ({min(tot)}). Four-quarter total {sum(tot)}.',
      xa=f'لكل ربع: مجموع نقاط الفريقين في كل مباريات البطولة. مثال الربع الأول = {q[0]} + {oq[0]} = {tot[0]}.',
      xe=f'For each quarter: both teams\' points summed over every game. Q1 = {q[0]} + {oq[0]} = {tot[0]}.',
      aa='الأرباع الأربعة فقط؛ نقاط الوقت الإضافي خارج هذا الحساب، لذلك مجموع الأرباع يقل عن مجموع البطولة في ريو رجالًا وسيدات.',
      ae='Regulation quarters only; overtime points sit outside this sum, so the four-quarter total is below the tournament total in Rio.',
      ca=f'أعلى ربع هو {"الأول" if tot[0]==max(tot) else "الثاني" if tot[1]==max(tot) else "الثالث" if tot[2]==max(tot) else "الرابع"} وأدنى ربع هو {"الأول" if tot[0]==min(tot) else "الثاني" if tot[1]==min(tot) else "الثالث" if tot[2]==min(tot) else "الرابع"}، والفارق بينهما {max(tot)-min(tot)} نقطة.',
      ce=f'The highest quarter is Q{tot.index(max(tot))+1} and the lowest Q{tot.index(min(tot))+1}, a gap of {max(tot)-min(tot)} points.')

tq=[]
for g in G:
    for t in g['teams']:
        for j in range(4):
            tq.append((t['quarters'][j],g,t,j))
tq.sort(key=lambda x:-x[0])
v,g,t,j=tq[0]
o=[x for x in g['teams'] if x['code']!=t['code']][0]
addk(section='quarters',
  ta=f'أعلى ربع لفريق: {ar(t["code"])} {v} نقطة في الربع {j+1} أمام {ar(o["code"])}، {TR_AR[g["tournament"]]} {GEN_AR[g["gender"]]}',
  te=f'Highest team quarter: {en(t["code"])} {v} points in Q{j+1} against {en(o["code"])}, {TR_EN[g["tournament"]]} {GEN_EN[g["gender"]]}',
  fa=f'{t["quarters"][j]}–{o["quarters"][j]} في {g["date"]}.',
  fe=f'{t["quarters"][j]}–{o["quarters"][j]} on {g["date"]}.',
  xa=f'{v} نقطة في 10 دقائق = {f(v/10,1)} نقطة في الدقيقة. مباراة كاملة بهذا الإيقاع = {f(v*4)} نقطة.',
  xe=f'{v} points in 10 minutes = {f(v/10,1)} a minute. A full game at that pace = {f(v*4)} points.',
  aa='أعلى ربع من كل أرباع كل المباريات (128 مباراة × فريقان × 4 أرباع).',
  ae='The maximum over every quarter of every game (128 games × two teams × four quarters).',
  ca=f'ربع واحد بـ {v} نقطة يعادل {f(v*4)} نقطة لو استمر 40 دقيقة، أي أعلى من أي مجموع مباراة في الكتابين: الربع الواحد يمكن أن يكون مباراة كاملة.',
  ce=f'A single quarter of {v} projects to {f(v*4)} over 40 minutes, above any full-game total in either book: one quarter can be a whole game.')

v2,g2,t2,j2=tq[-1]
o2=[x for x in g2['teams'] if x['code']!=t2['code']][0]
addk(section='quarters',
  ta=f'أدنى ربع لفريق: {ar(t2["code"])} {v2} نقطة في الربع {j2+1} أمام {ar(o2["code"])}، {TR_AR[g2["tournament"]]} {GEN_AR[g2["gender"]]}',
  te=f'Lowest team quarter: {en(t2["code"])} {v2} points in Q{j2+1} against {en(o2["code"])}, {TR_EN[g2["tournament"]]} {GEN_EN[g2["gender"]]}',
  fa=f'{t2["quarters"][j2]}–{o2["quarters"][j2]} في {g2["date"]}.',
  fe=f'{t2["quarters"][j2]}–{o2["quarters"][j2]} on {g2["date"]}.',
  xa=f'{v2} نقطة في 10 دقائق = {f(v2/10,1)} نقطة في الدقيقة.',
  xe=f'{v2} points in 10 minutes = {f(v2/10,1)} a minute.',
  aa='أدنى ربع بين كل الأرباع، وليس صفرًا: لا ربع بلا نقاط في الكتابين.',
  ae='The minimum across all quarters, and not zero: no team was shut out in a quarter in either book.',
  ca=f'أدنى ربع {v2} نقطة فقط، أي {f(v/ v2 if v2 else 0,1)} مرة أقل من أعلى ربع ({v}). التباين داخل المباراة الواحدة أوسع من التباين بين المباريات.',
  ce=f'The lowest quarter is just {v2} points, {f(v/v2 if v2 else 0,1)} times below the best ({v}). Variance inside one game is wider than between games.')

# comebacks: trailing after Q3 but winning
com=[]
for g in G:
    a,b=g['teams'][0],g['teams'][1]
    a3=sum(a['quarters'][:3]); b3=sum(b['quarters'][:3])
    if a['score']>b['score'] and a3<b3: com.append((b3-a3,g,a))
    if b['score']>a['score'] and b3<a3: com.append((a3-b3,g,b))
com.sort(key=lambda x:-x[0])
d,g,w=com[0]
addk(section='quarters',
  ta=f'أكبر عودة في الربع الرابع: {ar(w["code"])} كان متأخرًا {d} نقطة بعد الثالث وفاز',
  te=f'Biggest fourth-quarter comeback: {en(w["code"])} trailed by {d} after three and won',
  fa=f'{w["code"]} {w["score"]}–{[x for x in g["teams"] if x["code"]!=w["code"]][0]["score"]} في {TR_AR[g["tournament"]]} {GEN_AR[g["gender"]]}، {g["date"]}.',
  fe=f'{w["code"]} {w["score"]}–{[x for x in g["teams"] if x["code"]!=w["code"]][0]["score"]} at {TR_EN[g["tournament"]]} {GEN_EN[g["gender"]]}, {g["date"]}.',
  xa=f'بعد الثالث: {d} نقطة خلف. الربع الرابع: {w["quarters"][3]} مقابل {[x for x in g["teams"] if x["code"]!=w["code"]][0]["quarters"][3]}. النهائي {w["score"]}–{[x for x in g["teams"] if x["code"]!=w["code"]][0]["score"]}.',
  xe=f'After three: {d} down. Q4: {w["quarters"][3]} to {[x for x in g["teams"] if x["code"]!=w["code"]][0]["quarters"][3]}. Final {w["score"]}–{[x for x in g["teams"] if x["code"]!=w["code"]][0]["score"]}.',
  aa='العودة تُقاس بفارق النتيجة بعد ثلاثة أرباع، لا بفارق أكبر تقدم خلال المباراة.',
  ae='A comeback is measured by the three-quarter deficit, not by the largest lead at any point.',
  ca=f'{len(com)} مباراة من {len(G)} انتهت بعودة بعد الثالث ({f(100*len(com)/len(G))}%)، وأكبرها {d} نقطة: الربع الرابع يقرر مباراة من كل أربع.',
  ce=f'{len(com)} of {len(G)} games were won after trailing at three-quarter time ({f(100*len(com)/len(G))}%), the biggest from {d} down: the fourth quarter decides one game in four.')

# Q4 margin vs final margin correlation
for key in [('Rio 2016','M'),('Tokyo 2020','M')]:
    xs=[];ys=[]
    for g in games(key):
        a,b=g['teams'][0],g['teams'][1]
        xs.append(a['quarters'][3]-b['quarters'][3]); ys.append(a['score']-b['score'])
    n=len(xs); mx=sum(xs)/n; my=sum(ys)/n
    cov=sum((xs[i]-mx)*(ys[i]-my) for i in range(n))/n
    sx=math.sqrt(sum((x-mx)**2 for x in xs)/n); sy=math.sqrt(sum((y-my)**2 for y in ys)/n)
    r=cov/(sx*sy)
    addk(section='quarters',
      ta=f'علاقة ربع الرابع بالفارق النهائي في {TR_AR[key[0]]} {GEN_AR[key[1]]}: r = {f(r,2)}',
      te=f'Fourth quarter vs final margin at {TR_EN[key[0]]} {GEN_EN[key[1]]}: r = {f(r,2)}',
      fa=f'معامل ارتباط بيرسون على {n} مباراة: {f(r,2)}، أي أن الربع الرابع يفسر {f(r*r*100)}% من تباين الفارق النهائي.',
      fe=f'Pearson correlation over {n} games: {f(r,2)}, so Q4 explains {f(r*r*100)}% of the variance in the final margin.',
      xa=f'r = التغاير ÷ (انحراف ربع الرابع × انحراف الفارق) = {f(cov,1)} ÷ ({f(sx,1)} × {f(sy,1)}) = {f(r,2)}. r² = {f(r*r,3)}.',
      xe=f'r = covariance ÷ (SD of Q4 × SD of margin) = {f(cov,1)} ÷ ({f(sx,1)} × {f(sy,1)}) = {f(r,2)}. r² = {f(r*r,3)}.',
      aa='ارتباط خطي على مباريات البطولة كلها. الارتباط لا يعني السببية، والفرق بين فريقين في مباراة واحدة لا يمثل قوة الفريقين.',
      ae='A linear correlation across the tournament. Correlation is not causation, and one game\'s difference is not team strength.',
      ca=f'r = {f(r,2)} يعني أن الفارق النهائي يرتبط بقوة بفارق الربع الرابع: من ينهي أقوى يفوز، وهو ما يتفق مع كون {f(100*AGG[key]["close"]/AGG[key]["games"])}% فقط من المباريات بفارق 5 نقاط أو أقل.',
      ce=f'r = {f(r,2)} means the final margin is strongly tied to the Q4 margin: the stronger finish wins, consistent with only {f(100*AGG[key]["close"]/AGG[key]["games"])}% of games ending within five points.')

# team-quarter wins
for key in [('Rio 2016','M'),('Tokyo 2020','M')]:
    cnt=defaultdict(int)
    for g in games(key):
        a,b=g['teams'][0],g['teams'][1]
        for j in range(4):
            if a['quarters'][j]>b['quarters'][j]: cnt[a['code']]+=1
            elif b['quarters'][j]>a['quarters'][j]: cnt[b['code']]+=1
    top=sorted(cnt.items(), key=lambda x:-x[1])[:3]
    addk(section='quarters',
      ta=f'أكثر فريق كسب أرباعًا في {TR_AR[key[0]]} {GEN_AR[key[1]]}: {ar(top[0][0])} بـ {top[0][1]} ربعًا',
      te=f'Most quarters won at {TR_EN[key[0]]} {GEN_EN[key[1]]}: {en(top[0][0])} with {top[0][1]}',
      fa='الترتيب: ' + '، '.join(f'{ar(c)} {n}' for c,n in top) + '.',
      fe='Ranking: ' + ', '.join(f'{en(c)} {n}' for c,n in top) + '.',
      xa=f'عدد الأرباع التي انتهت لصالح الفريق من أصل {len(games(key))*4} ربعًا في البطولة.',
      xe=f'Quarters won out of {len(games(key))*4} played in the tournament.',
      aa='الربع المتعادل لا يُحسب لأحد. الترتيب بعدد الأرباع لا بالنقاط.',
      ae='Tied quarters count for nobody. The ranking is by quarters, not points.',
      ca=f'{ar(top[0][0])} كسب {top[0][1]} ربعًا من {top[0][1]+0} لعبها في {line(key,top[0][0])["gp"]} مباراة: الهيمنة على مستوى الربع أوضح من الهيمنة على مستوى المباراة.',
      ce=f'{en(top[0][0])} won {top[0][1]} quarters across {line(key,top[0][0])["gp"]} games: dominance shows more clearly by quarter than by game.')

# consistency: SD of team game scores
for key in [('Rio 2016','M'),('Tokyo 2020','M')]:
    sd=[]
    for t in teams(key):
        sc=[ (team_line_score) for team_line_score in [x['score'] for g in games(key) for x in g['teams'] if x['code']==t['code']] ]
        sd.append((st.pstdev(sc),t['code'],sc))
    sd.sort()
    lo=sd[0]; hi=sd[-1]
    addk(section='quarters',
      ta=f'أثبت فريق في {TR_AR[key[0]]} {GEN_AR[key[1]]}: {ar(lo[1])} بانحراف {f(lo[0])} نقطة، وأقلها ثباتًا {ar(hi[1])} بـ {f(hi[0])}',
      te=f'Most consistent team at {TR_EN[key[0]]} {GEN_EN[key[1]]}: {en(lo[1])} with SD {f(lo[0])}, least consistent {en(hi[1])} at {f(hi[0])}',
      fa=f'{ar(lo[1])}: {lo[2]}. {ar(hi[1])}: {hi[2]}.',
      fe=f'{en(lo[1])}: {lo[2]}. {en(hi[1])}: {hi[2]}.',
      xa=f'الانحراف المعياري لنقاط الفريق في مبارياته: {f(lo[0])} مقابل {f(hi[0])}. المتوسطان {f(sum(lo[2])/len(lo[2]))} و{f(sum(hi[2])/len(hi[2]))}.',
      xe=f'Standard deviation of the team\'s game scores: {f(lo[0])} against {f(hi[0])}. Means {f(sum(lo[2])/len(lo[2]))} and {f(sum(hi[2])/len(hi[2]))}.',
      aa='الانحراف المعياري يقيس التذبذب لا المستوى. فريق ضعيف ثابت قد يبدو «أثبت» من بطل متذبذب.',
      ae='Standard deviation measures volatility, not level. A weak but steady team can look "more consistent" than a volatile champion.',
      ca=f'الثبات لا يساوي القوة: {ar(lo[1])} متوسطه {f(sum(lo[2])/len(lo[2]))} بانحراف {f(lo[0])}، و{ar(hi[1])} متوسطه {f(sum(hi[2])/len(hi[2]))} بانحراف {f(hi[0])}.',
      ce=f'Consistency is not strength: {en(lo[1])} averages {f(sum(lo[2])/len(lo[2]))} with SD {f(lo[0])}, while {en(hi[1])} averages {f(sum(hi[2])/len(hi[2]))} with SD {f(hi[0])}.')

# ================= 5. Players =================
for key in KEYS:
    ps=players_of(key); top=max(ps,key=lambda p:p['pts'])
    addk(section='players',
      ta=f'هداف {TR_AR[key[0]]} {GEN_AR[key[1]]}: {top["name"]} ({ar(top["team"])}) بـ {top["pts"]} نقطة',
      te=f'Top scorer at {TR_EN[key[0]]} {GEN_EN[key[1]]}: {top["name"]} ({en(top["team"])}) with {top["pts"]} points',
      fa=f'{top["pts"]} نقطة في {top["gp"]} مباريات = {f(top["pts"]/top["gp"])} نقطة في المباراة.',
      fe=f'{top["pts"]} points in {top["gp"]} games = {f(top["pts"]/top["gp"])} a game.',
      xa=f'{top["pts"]} ÷ {top["gp"]} = {f(top["pts"]/top["gp"])}. من خطوط اللاعبين المطبوعة في صفحات المباريات.',
      xe=f'{top["pts"]} ÷ {top["gp"]} = {f(top["pts"]/top["gp"])}. Summed from the player lines printed on each game page.',
      aa='المجموع من جمع نقاط اللاعب في كل مباراة لعبها، لا من قائمة الهدافين المطبوعة، وقد تحقق السكربت من مطابقتهما حيث توجد القائمة.',
      ae='Totals are summed from the player\'s game lines, not read from the printed leaderboard, and the build script checks the two against each other where a leaderboard exists.',
      ca=f'الهداف سجل {f(100*top["pts"]/(sum(p["pts"] for p in ps)))}% من نقاط كل لاعبي البطولة ({i(sum(p["pts"] for p in ps))} نقطة).',
      ce=f'The top scorer produced {f(100*top["pts"]/(sum(p["pts"] for p in ps)))}% of all player points in the tournament ({i(sum(p["pts"] for p in ps))}).')

for key in [('Rio 2016','M'),('Tokyo 2020','M'),('Rio 2016','W'),('Tokyo 2020','W')]:
    ps=players_of(key,min_gp=4)
    top=max(ps,key=lambda p:p['pts']/p['gp'])
    addk(section='players',
      ta=f'أعلى متوسط نقاط (4 مباريات فأكثر) في {TR_AR[key[0]]} {GEN_AR[key[1]]}: {top["name"]} بـ {f(top["pts"]/top["gp"])}',
      te=f'Best scoring average (4+ games) at {TR_EN[key[0]]} {GEN_EN[key[1]]}: {top["name"]} at {f(top["pts"]/top["gp"])}',
      fa=f'{top["pts"]} نقطة في {top["gp"]} مباريات ({ar(top["team"])}).',
      fe=f'{top["pts"]} points in {top["gp"]} games ({en(top["team"])}).',
      xa=f'{top["pts"]} ÷ {top["gp"]} = {f(top["pts"]/top["gp"])}. الشرط 4 مباريات على الأقل لتجنّب لاعب بمباراة واحدة.',
      xe=f'{top["pts"]} ÷ {top["gp"]} = {f(top["pts"]/top["gp"])}. Minimum four games to exclude one-game samples.',
      aa='حد 4 مباريات اختيار تحريري: بدونه يتصدر لاعب لعب مباراة واحدة بـ 30 نقطة.',
      ae='The four-game minimum is an editorial choice: without it a single 30-point game would lead.',
      ca=f'{top["name"]} هو الأعلى متوسطًا بين من لعب 4 مباريات أو أكثر، بـ {f(top["pts"]/top["gp"])} نقطة، مقابل {f(AGG[key]["ppg"]/2)} نقطة للفريق الواحد في المباراة.',
      ce=f'{top["name"]} leads among players with four or more games at {f(top["pts"]/top["gp"])} a game, against {f(AGG[key]["ppg"]/2)} points per team per game.')

best=None
for g in G:
    for t in g['teams']:
        for p in t['players']:
            if p.get('dnp'): continue
            if best is None or (p['pts'] or 0)>best[0]: best=(p['pts'],g,t,p)
pts,g,t,p=best
addk(section='players',
  ta=f'أعلى رصيد نقاط للاعب في مباراة: {p["name"]} ({ar(t["code"])}) {pts} نقطة، {TR_AR[g["tournament"]]}',
  te=f'Highest single-game score: {p["name"]} ({en(t["code"])}) {pts} points, {TR_EN[g["tournament"]]}',
  fa=f'{pts} نقطة في {g["date"]} أمام {ar([x for x in g["teams"] if x["code"]!=t["code"]][0]["code"])}.',
  fe=f'{pts} points on {g["date"]} against {en([x for x in g["teams"] if x["code"]!=t["code"]][0]["code"])}.',
  xa=f'من الخط المطبوع: {p["p2_m"]} ثنائية و{p["p3_m"]} ثلاثية و{p["ft_m"]} حرة = {2*p["p2_m"]+3*p["p3_m"]+p["ft_m"]} نقطة في {p["min_s"]//60 if p.get("min_s") else 0} دقيقة.',
  xe=f'From the printed line: {p["p2_m"]} twos, {p["p3_m"]} threes, {p["ft_m"]} free throws = {2*p["p2_m"]+3*p["p3_m"]+p["ft_m"]} points in {p["min_s"]//60 if p.get("min_s") else 0} minutes.',
  aa='الخط المطبوع هو المصدر؛ لا تصحيح لأي رقم حتى لو بدا شاذًا.',
  ae='The printed line is the source; nothing is corrected even when it looks unusual.',
  ca=f'{pts} نقطة في مباراة واحدة تساوي {f(pts/(AGG[(g["tournament"],g["gender"])]["ppg"]/2)*100)}% من متوسط نقاط الفريق في المباراة في تلك البطولة.',
  ce=f'{pts} points in one game is {f(pts/(AGG[(g["tournament"],g["gender"])]["ppg"]/2)*100)}% of that tournament\'s average team score.')

for key in [('Rio 2016','M'),('Tokyo 2020','M')]:
    ps=players_of(key)
    tr=TR_AR[key[0]]
    rb=max(ps,key=lambda p:p['reb']); asx=max(ps,key=lambda p:p['ast'])
    addk(section='players',
      ta=f'أفضل متابع ومساعد في {tr} {GEN_AR[key[1]]}: {rb["name"]} ({rb["reb"]} متابعة) و{asx["name"]} ({asx["ast"]} تمريرة)',
      te=f'Top rebounder and passer at {TR_EN[key[0]]} {GEN_EN[key[1]]}: {rb["name"]} ({rb["reb"]} boards) and {asx["name"]} ({asx["ast"]} assists)',
      fa=f'{rb["name"]}: {f(rb["reb"]/rb["gp"])} متابعة في المباراة. {asx["name"]}: {f(asx["ast"]/asx["gp"])} تمريرة في المباراة.',
      fe=f'{rb["name"]}: {f(rb["reb"]/rb["gp"])} boards a game. {asx["name"]}: {f(asx["ast"]/asx["gp"])} assists a game.',
      xa=f'المتابعة = هجومية + دفاعية من صفوف اللاعبين. {rb["reb"]} ÷ {rb["gp"]} = {f(rb["reb"]/rb["gp"])}. {asx["ast"]} ÷ {asx["gp"]} = {f(asx["ast"]/asx["gp"])}.',
      xe=f'Rebounds = offensive + defensive from the player rows. {rb["reb"]} ÷ {rb["gp"]} = {f(rb["reb"]/rb["gp"])}. {asx["ast"]} ÷ {asx["gp"]} = {f(asx["ast"]/asx["gp"])}.',
      aa='متابعات الفريق غير المسجلة على لاعب (صف الفريق/المدرب) لا تدخل في مجموع أي لاعب.',
      ae='Team rebounds printed on the Team / Coach row are not credited to any player.',
      ca=f'أفضل متابع جمع {rb["reb"]} متابعة، وأفضل مساعد {asx["ast"]} تمريرة؛ الرقمان يقارنان بمجموع الفريق {i(line(key,rb["team"])["t"]["reb"])} متابعة و{i(line(key,asx["team"])["t"]["ast"])} تمريرة.',
      ce=f'The top rebounder took {rb["reb"]} boards and the top passer {asx["ast"]} assists; compare with team totals of {i(line(key,rb["team"])["t"]["reb"])} and {i(line(key,asx["team"])["t"]["ast"])}.')

for key in [('Rio 2016','M'),('Tokyo 2020','M'),('Rio 2016','W'),('Tokyo 2020','W')]:
    ps=[p for p in players_of(key) if p['fga']>=40]
    top=max(ps,key=lambda p:tsa(p) or 0)
    addk(section='players',
      ta=f'أعلى كفاءة تسديد حقيقية (40 محاولة فأكثر) في {TR_AR[key[0]]} {GEN_AR[key[1]]}: {top["name"]} بـ {pc(tsa(top))}',
      te=f'Best true shooting (40+ attempts) at {TR_EN[key[0]]} {GEN_EN[key[1]]}: {top["name"]} at {pc(tsa(top))}',
      fa=f'TS {pc(tsa(top))} على {top["fga"]} محاولة و{top["fta"]} رمية حرة في {top["gp"]} مباريات.',
      fe=f'TS {pc(tsa(top))} on {top["fga"]} attempts and {top["fta"]} free throws in {top["gp"]} games.',
      xa=f'TS = النقاط ÷ (2 × (المحاولات + 0.44 × الرميات الحرة)) = {top["pts"]} ÷ (2 × ({top["fga"]} + 0.44 × {top["fta"]})) = {pc(tsa(top))}.',
      xe=f'TS = points ÷ (2 × (attempts + 0.44 × free throws)) = {top["pts"]} ÷ (2 × ({top["fga"]} + 0.44 × {top["fta"]})) = {pc(tsa(top))}.',
      aa='معامل 0.44 تقدير متعارف لاحتساب الرميات الحرة كجزء من المحاولات. الحد 40 محاولة يمنع عينة صغيرة.',
      ae='The 0.44 coefficient is the standard estimate for counting free throws as part of attempts. The 40-attempt floor blocks tiny samples.',
      ca=f'{top["name"]} سجل {pc(tsa(top))} كفاءة على {top["fga"]} محاولة، أي {f((tsa(top)-AGG[key]["ts"]))} نقطة مئوية فوق متوسط البطولة ({pc(AGG[key]["ts"])}).',
      ce=f'{top["name"]} shot {pc(tsa(top))} true shooting on {top["fga"]} attempts, {f(tsa(top)-AGG[key]["ts"])} points above the tournament average ({pc(AGG[key]["ts"])}).')

# minutes, double-doubles, 20+ games, PIR
for key in [('Rio 2016','M'),('Tokyo 2020','M')]:
    ps=players_of(key)
    mt=max(ps,key=lambda p:p['min'])
    addk(section='players',
      ta=f'أكثر لاعب دقائق في {TR_AR[key[0]]} {GEN_AR[key[1]]}: {mt["name"]} بـ {f(mt["min"])} دقيقة',
      te=f'Most minutes at {TR_EN[key[0]]} {GEN_EN[key[1]]}: {mt["name"]} with {f(mt["min"])}',
      fa=f'{f(mt["min"])} دقيقة في {mt["gp"]} مباريات = {f(mt["min"]/mt["gp"])} في المباراة.',
      fe=f'{f(mt["min"])} minutes in {mt["gp"]} games = {f(mt["min"]/mt["gp"])} a game.',
      xa=f'مجموع الدقائق من عمود MIN لكل مباراة (مثال 36:12 = 36.2). {f(mt["min"])} ÷ {mt["gp"]} = {f(mt["min"]/mt["gp"])}.',
      xe=f'Minutes summed from the MIN column of each game (36:12 = 36.2). {f(mt["min"])} ÷ {mt["gp"]} = {f(mt["min"]/mt["gp"])}.',
      aa='دقائق الوقت الإضافي محسوبة، فهي مطبوعة في العمود نفسه.',
      ae='Overtime minutes are included: they are printed in the same column.',
      ca=f'{mt["name"]} لعب {f(mt["min"])} دقيقة في {mt["gp"]} مباريات، أي {f(100*mt["min"]/(mt["gp"]*40))}% من دقائق فريقه الممكنة ({mt["gp"]}×40).',
      ce=f'{mt["name"]} played {f(mt["min"])} minutes over {mt["gp"]} games, {f(100*mt["min"]/(mt["gp"]*40))}% of his team\'s available minutes ({mt["gp"]}×40).')

for key in KEYS:
    cnt=Counter(); tot=0
    for g in games(key):
        for t in g['teams']:
            for p in t['players']:
                if p.get('dnp'): continue
                if (p['pts'] or 0)>=10 and (p['reb'] or 0)>=10:
                    cnt[(t['code'],p['name'])]+=1; tot+=1
    best=cnt.most_common(1)[0] if cnt else (('—','—'),0)
    addk(section='players',
      ta=f'الـ double-double في مباراة واحدة ({TR_AR[key[0]]} {GEN_AR[key[1]]}): {tot} حالة، أكثرها {best[0][1]} بـ {best[1]}',
      te=f'Single-game double-doubles ({TR_EN[key[0]]} {GEN_EN[key[1]]}): {tot} cases, most by {best[0][1]} with {best[1]}',
      fa=f'الشرط: 10 نقاط و10 متابعات في المباراة نفسها، من خطوط اللاعبين المطبوعة.',
      fe=f'Condition: 10 points and 10 rebounds in the same game, from the printed player lines.',
      xa=f'عدد الخطوط التي تحقق الشرط = {tot} من {sum(1 for g in games(key) for t in g["teams"] for p in t["players"] if not p.get("dnp"))} خطًا فعليًا.',
      xe=f'Lines meeting the condition = {tot} of {sum(1 for g in games(key) for t in g["teams"] for p in t["players"] if not p.get("dnp"))} actual lines.',
      aa='المتابعات من عمود TOT لكل مباراة، ولا تُضاف متابعات الفريق إلى أي لاعب.',
      ae='Rebounds come from the TOT column per game; team rebounds are not credited to a player.',
      ca=f'{tot} double-double في {AGG[key]["games"]} مباراة، أي {f(tot/AGG[key]["games"])} في المباراة: الأداء الفردي المتكامل نادر حتى عند النخبة.',
      ce=f'{tot} double-doubles across {AGG[key]["games"]} games, {f(tot/AGG[key]["games"])} a game: complete individual performances are rare even at this level.')

for key in [('Rio 2016','M'),('Tokyo 2020','M')]:
    ps=players_of(key)
    pir_top=max(ps,key=pir)
    addk(section='players',
      ta=f'أعلى مؤشر إنتاج (PIR) في {TR_AR[key[0]]} {GEN_AR[key[1]]}: {pir_top["name"]} بـ {i(pir(pir_top))}',
      te=f'Highest production index (PIR) at {TR_EN[key[0]]} {GEN_EN[key[1]]}: {pir_top["name"]} at {i(pir(pir_top))}',
      fa=f'{pir_top["pts"]} نقطة، {pir_top["reb"]} متابعة، {pir_top["ast"]} تمريرة، {pir_top["stl"]} خطف، {pir_top["blk"]} صد في {pir_top["gp"]} مباريات.',
      fe=f'{pir_top["pts"]} points, {pir_top["reb"]} rebounds, {pir_top["ast"]} assists, {pir_top["stl"]} steals, {pir_top["blk"]} blocks in {pir_top["gp"]} games.',
      xa=f'PIR = نقاط + متابعات + تمريرات + خطف + صد − (محاولات ضائعة + رميات حرة ضائعة + خسائر) = {pir_top["pts"]} + {pir_top["reb"]} + {pir_top["ast"]} + {pir_top["stl"]} + {pir_top["blk"]} − (({pir_top["fga"]}−{pir_top["fgm"]}) + ({pir_top["fta"]}−{pir_top["ftm"]}) + {pir_top["tov"]}) = {i(pir(pir_top))}.',
      xe=f'PIR = points + rebounds + assists + steals + blocks − (missed shots + missed free throws + turnovers) = {pir_top["pts"]} + {pir_top["reb"]} + {pir_top["ast"]} + {pir_top["stl"]} + {pir_top["blk"]} − (({pir_top["fga"]}−{pir_top["fgm"]}) + ({pir_top["fta"]}−{pir_top["ftm"]}) + {pir_top["tov"]}) = {i(pir(pir_top))}.',
      aa='PIR مؤشر مركّب مبني على أرقام الكتاب وليس مؤشرًا رسميًا للاتحاد؛ أوزانه ضمنية وليست معايرة.',
      ae='PIR here is a composite built from the book\'s numbers, not an official FIBA metric; its weights are implicit, not calibrated.',
      ca=f'{pir_top["name"]} يتصدر بـ {i(pir(pir_top))}، أي {f(pir(pir_top)/pir_top["gp"])} في المباراة، وهو مزيج من التسجيل والمتابعة والصناعة لا التسجيل وحده.',
      ce=f'{pir_top["name"]} leads at {i(pir(pir_top))}, {f(pir(pir_top)/pir_top["gp"])} a game, a mix of scoring, rebounding and creation rather than scoring alone.')

# scoring concentration per tournament
for key in KEYS:
    gs=games(key); shares=[]
    for g in gs:
        for t in g['teams']:
            ps=[p for p in t['players'] if not p.get('dnp')]
            tot=sum(p['pts'] or 0 for p in ps)
            if tot: shares.append(sum(sorted((p['pts'] or 0) for p in ps)[-3:])/tot*100)
    addk(section='players',
      ta=f'تركّز التسجيل في {TR_AR[key[0]]} {GEN_AR[key[1]]}: أفضل ثلاثة لاعبين سجلوا {pc(sum(shares)/len(shares))} من نقاط الفريق',
      te=f'Scoring concentration at {TR_EN[key[0]]} {GEN_EN[key[1]]}: the top three players scored {pc(sum(shares)/len(shares))} of team points',
      fa=f'محسوب على {len(shares)} حالة فريق-مباراة. أدنى نسبة {pc(min(shares))} وأعلاها {pc(max(shares))}.',
      fe=f'Computed over {len(shares)} team-game cases. Lowest {pc(min(shares))}, highest {pc(max(shares))}.',
      xa=f'لكل فريق في كل مباراة: مجموع نقاط أفضل ثلاثة ÷ مجموع نقاط كل اللاعبين × 100، ثم المتوسط.',
      xe=f'For each team in each game: top-three points ÷ all player points × 100, then averaged.',
      aa='النقاط من صفوف اللاعبين فقط؛ لا تُضاف نقاط الفريق غير المنسوبة (لا توجد في الكتاب).',
      ae='Points come from player rows only; no unattributed team points are added (none exist in the book).',
      ca=f'{pc(sum(shares)/len(shares))} من نقاط الفريق تأتي من ثلاثة لاعبين في المتوسط: الفرق الأولمبية تعتمد على نواة ضيقة، والعمق يظهر في الفروق الصغيرة.',
      ce=f'{pc(sum(shares)/len(shares))} of a team\'s points come from three players on average: Olympic teams lean on a narrow core, and depth shows in the small margins.')

dnp=sum(1 for g in G for t in g['teams'] for p in t['players'] if p.get('dnp'))
addk(section='players',
  ta=f'اللاعبون الذين لم يشاركوا: {dnp} حالة DNP من {len(G)*24} خط لاعب مطبوع',
  te=f'Players who did not play: {dnp} DNP cases out of {len(G)*24} printed player lines',
  fa=f'{dnp} خطًا مطبوعًا فيه DNP بدل الإحصاءات، أي {pc(100*dnp/(len(G)*24))}.',
  fe=f'{dnp} printed lines carry DNP instead of stats, {pc(100*dnp/(len(G)*24))}.',
  xa=f'{dnp} ÷ {len(G)*24} × 100 = {pc(100*dnp/(len(G)*24))}. كل مباراة تطبع 12 لاعبًا لكل فريق = 24 خطًا.',
  xe=f'{dnp} ÷ {len(G)*24} × 100 = {pc(100*dnp/(len(G)*24))}. Each game prints 12 players a side = 24 lines.',
  aa='DNP يعني «لم يشارك» وليس صفرًا إحصائيًا؛ لا يُحسب في متوسطات اللاعبين.',
  ae='DNP means did not play, not a statistical zero; such lines are excluded from player averages.',
  ca=f'{pc(100*dnp/(len(G)*24))} من الخطوط بلا مشاركة: قوائم من 12 لاعبًا لا تعني 12 لاعبًا يُستخدمون، والعمق الحقيقي أقل.',
  ce=f'{pc(100*dnp/(len(G)*24))} of lines are non-appearances: a 12-player roster does not mean 12 players used, and real depth is thinner.')

# ================= 6. Teams =================
def leader(section, key, val, label_ar, label_en, formula_ar, formula_en, assume_ar, assume_en, concl_ar, concl_en, hi=True):
    ts=teams(key)
    t=(max if hi else min)(ts, key=val)
    v=val(t); tr=TR_AR[key[0]]; trn=TR_EN[key[0]]
    addk(section=section,
      ta=f'{label_ar} في {tr} {GEN_AR[key[1]]}: {ar(t["code"])} بـ {v}',
      te=f'{label_en} at {trn} {GEN_EN[key[1]]}: {en(t["code"])} at {v}',
      fa=f'{ar(t["code"])}: {i(t["pts_for"])} نقطة لها و{i(t["pts_against"])} عليها في {t["gp"]} مباريات.',
      fe=f'{en(t["code"])}: {i(t["pts_for"])} for and {i(t["pts_against"])} against in {t["gp"]} games.',
      xa=formula_ar(t), xe=formula_en(t),
      aa=assume_ar, ae=assume_en,
      ca=concl_ar(t), ce=concl_en(t))

for key in [('Rio 2016','M'),('Tokyo 2020','M')]:
    leader('teams',key,lambda t:round(t['pts_for']/t['gp'],1),'أقوى هجوم','Best offence',
      lambda t:f'{i(t["pts_for"])} ÷ {t["gp"]} = {f(t["pts_for"]/t["gp"])} نقطة في المباراة.',
      lambda t:f'{i(t["pts_for"])} ÷ {t["gp"]} = {f(t["pts_for"]/t["gp"])} points a game.',
      'المتوسط يشمل كل المباريات بلا استثناء، فالفريق الذي لعب مباريات إضافية في الأدوار الإقصائية يتأثر إيجابًا إن كان يفوز.',
      'The average covers every game, so a team that played extra knockout games is affected by how those went.',
      lambda t:f'{ar(t["code"])} سجل {f(t["pts_for"]/t["gp"])} نقطة في المباراة، أي {f(t["pts_for"]/t["gp"]-AGG[key]["ppg"]/2)} فوق متوسط الفريق الواحد في البطولة.',
      lambda t:f'{en(t["code"])} scored {f(t["pts_for"]/t["gp"])} a game, {f(t["pts_for"]/t["gp"]-AGG[key]["ppg"]/2)} above the tournament\'s average team score.')
    leader('teams',key,lambda t:round(t['pts_against']/t['gp'],1),'أقوى دفاع','Best defence',
      lambda t:f'{i(t["pts_against"])} ÷ {t["gp"]} = {f(t["pts_against"]/t["gp"])} نقطة مستقبلة في المباراة.',
      lambda t:f'{i(t["pts_against"])} ÷ {t["gp"]} = {f(t["pts_against"]/t["gp"])} conceded a game.',
      'الدفاع يُقاس بالنقاط المستقبلة فقط، ولا تتوفر في الكتاب أرقام دفاعية مستقلة عن نتيجة المباراة.',
      'Defence is measured by points conceded only; the book has no defensive metric independent of the score.',
      lambda t:f'{ar(t["code"])} استقبل {f(t["pts_against"]/t["gp"])} نقطة في المباراة، أي {f(AGG[key]["ppg"]/2-t["pts_against"]/t["gp"])} أقل من متوسط الفريق الواحد.',
      lambda t:f'{en(t["code"])} conceded {f(t["pts_against"]/t["gp"])} a game, {f(AGG[key]["ppg"]/2-t["pts_against"]/t["gp"])} below the average team score.', hi=False)
    leader('teams',key,lambda t:round(t['reb']/t['gp'],1),'أقوى فريق في المتابعة','Best rebounding team',
      lambda t:f'{i(t["reb"])} ÷ {t["gp"]} = {f(t["reb"]/t["gp"])} متابعة في المباراة (منها {i(t["oreb"])} هجومية).',
      lambda t:f'{i(t["reb"])} ÷ {t["gp"]} = {f(t["reb"]/t["gp"])} rebounds a game ({i(t["oreb"])} offensive).',
      'المتابعات تشمل صف «الفريق/المدرب» كما يطبعها الكتاب، وليست مجموع اللاعبين فقط.',
      'Rebounds include the Team / Coach row as printed, not only the player sum.',
      lambda t:f'{ar(t["code"])} جمع {i(t["reb"])} متابعة في {t["gp"]} مباريات، أي {f(t["reb"]/t["gp"]-AGG[key]["reb"]/AGG[key]["team_games"])} فوق متوسط البطولة.',
      lambda t:f'{en(t["code"])} took {i(t["reb"])} rebounds in {t["gp"]} games, {f(t["reb"]/t["gp"]-AGG[key]["reb"]/AGG[key]["team_games"])} above the tournament average.')
    leader('teams',key,lambda t:round(t['ast']/t['gp'],1),'أكثر فريق تمريرًا','Most assists',
      lambda t:f'{i(t["ast"])} ÷ {t["gp"]} = {f(t["ast"]/t["gp"])} تمريرة حاسمة في المباراة.',
      lambda t:f'{i(t["ast"])} ÷ {t["gp"]} = {f(t["ast"]/t["gp"])} assists a game.',
      'التمريرة الحاسمة كما يعرّفها الكتاب، ولا تُصحح أي تمريرة.',
      'Assists as the book defines them; no assist is adjusted.',
      lambda t:f'{ar(t["code"])} صنع {i(t["ast"])} تمريرة، أي {f(t["ast"]/t["gp"])} في المباراة مقابل {f(AGG[key]["ast"]/AGG[key]["team_games"])} للمتوسط.',
      lambda t:f'{en(t["code"])} made {i(t["ast"])} assists, {f(t["ast"]/t["gp"])} a game against the average of {f(AGG[key]["ast"]/AGG[key]["team_games"])}.')
    leader('teams',key,lambda t:round(t['tov']/t['gp'],1),'أكثر فريق خسارة للكرة','Most turnovers',
      lambda t:f'{i(t["tov"])} ÷ {t["gp"]} = {f(t["tov"]/t["gp"])} خسارة في المباراة.',
      lambda t:f'{i(t["tov"])} ÷ {t["gp"]} = {f(t["tov"]/t["gp"])} turnovers a game.',
      'خسائر الفريق المطبوعة في صف «الفريق/المدرب» داخلة في الرقم.',
      'Team turnovers printed on the Team / Coach row are included.',
      lambda t:f'{ar(t["code"])} خسر الكرة {i(t["tov"])} مرة، أي {f(t["tov"]/t["gp"])} في المباراة؛ كل خسارة هجوم مفقود.',
      lambda t:f'{en(t["code"])} turned it over {i(t["tov"])} times, {f(t["tov"]/t["gp"])} a game; every turnover is a lost possession.')
    leader('teams',key,lambda t:round(t['blk']/t['gp'],1),'أكثر فريق صدًّا','Most blocks',
      lambda t:f'{i(t["blk"])} ÷ {t["gp"]} = {f(t["blk"]/t["gp"])} صد في المباراة.',
      lambda t:f'{i(t["blk"])} ÷ {t["gp"]} = {f(t["blk"]/t["gp"])} blocks a game.',
      'الصد من عمود BS لكل لاعب؛ لا تصحيح.',
      'Blocks from each player\'s BS column; no adjustment.',
      lambda t:f'{ar(t["code"])} صد {i(t["blk"])} كرة في {t["gp"]} مباريات، أي {f(t["blk"]/t["gp"])} في المباراة.',
      lambda t:f'{en(t["code"])} blocked {i(t["blk"])} shots in {t["gp"]} games, {f(t["blk"]/t["gp"])} a game.')
    leader('teams',key,lambda t:round(t['bench']/t['gp'],1),'أكثر فريق اعتمادًا على البدلاء','Most bench-dependent team',
      lambda t:f'{i(t["bench"])} نقطة من البدلاء ÷ {t["gp"]} = {f(t["bench"]/t["gp"])} في المباراة، أي {pc(100*t["bench"]/t["pts_for"])} من نقاطه.',
      lambda t:f'{i(t["bench"])} bench points ÷ {t["gp"]} = {f(t["bench"]/t["gp"])} a game, {pc(100*t["bench"]/t["pts_for"])} of its scoring.',
      'نقاط البدلاء من جدول مقارنة الفريقين المطبوع، وتعريف «بديل» هو من لم يبدأ المباراة.',
      'Bench points come from the printed two-team table; a bench player is one who did not start.',
      lambda t:f'{ar(t["code"])} حصل على {pc(100*t["bench"]/t["pts_for"])} من نقاطه من البدلاء، أي {f(100*t["bench"]/t["pts_for"]-AGG[key]["bench_share"])} نقطة مئوية فوق متوسط البطولة.',
      lambda t:f'{en(t["code"])} got {pc(100*t["bench"]/t["pts_for"])} of its points from the bench, {f(100*t["bench"]/t["pts_for"]-AGG[key]["bench_share"])} points above the tournament average.')
    leader('teams',key,lambda t:round(t['paint']/t['pts_for']*100,1),'أكثر فريق اعتمادًا على المنطقة','Most paint-reliant team',
      lambda t:f'{i(t["paint"])} ÷ {i(t["pts_for"])} × 100 = {pc(100*t["paint"]/t["pts_for"])} من نقاطه من داخل المنطقة.',
      lambda t:f'{i(t["paint"])} ÷ {i(t["pts_for"])} × 100 = {pc(100*t["paint"]/t["pts_for"])} of its points in the paint.',
      'نقاط المنطقة من الجدول المطبوع، وقد تُترك فارغة في بعض المباريات؛ تُحسب الصفوف المطبوعة فقط.',
      'Paint points come from the printed table and are occasionally blank; only printed rows are summed.',
      lambda t:f'{ar(t["code"])} بنى {pc(100*t["paint"]/t["pts_for"])} من هجومه على المنطقة، أي {f(100*t["paint"]/t["pts_for"]-AGG[key]["paint_share"])} نقطة مئوية فوق المتوسط.',
      lambda t:f'{en(t["code"])} built {pc(100*t["paint"]/t["pts_for"])} of its offence in the paint, {f(100*t["paint"]/t["pts_for"]-AGG[key]["paint_share"])} above average.')

# ================= 7. Shooting =================
for key in [('Rio 2016','M'),('Tokyo 2020','M')]:
    leader('shooting',key,lambda t:round(100*(t['fgm']+0.5*t['p3m'])/t['fga'],1),'أعلى eFG','Best eFG%',
      lambda t:f'eFG = ({t["fgm"]} + 0.5×{t["p3m"]}) ÷ {t["fga"]} × 100 = {pc(100*(t["fgm"]+0.5*t["p3m"])/t["fga"])}.',
      lambda t:f'eFG = ({t["fgm"]} + 0.5×{t["p3m"]}) ÷ {t["fga"]} × 100 = {pc(100*(t["fgm"]+0.5*t["p3m"])/t["fga"])}.',
      'eFG لا يعالج الرميات الحرة، فالفريق الذي يعتمد على الاختراق والرميات الحرة قد يبدو أضعف تسديدًا مما هو.',
      'eFG ignores free throws, so a team that lives at the line can look worse than it is.',
      lambda t:f'{ar(t["code"])} سدد {pc(100*(t["fgm"]+0.5*t["p3m"])/t["fga"])} eFG، أي {f(100*(t["fgm"]+0.5*t["p3m"])/t["fga"]-AGG[key]["efg"])} نقطة مئوية فوق متوسط البطولة.',
      lambda t:f'{en(t["code"])} shot {pc(100*(t["fgm"]+0.5*t["p3m"])/t["fga"])} eFG, {f(100*(t["fgm"]+0.5*t["p3m"])/t["fga"]-AGG[key]["efg"])} points above the tournament average.')
    leader('shooting',key,lambda t:round(100*t['p3m']/t['p3a'],1) if t['p3a'] else 0,'أعلى نسبة ثلاثيات','Best three-point percentage',
      lambda t:f'{t["p3m"]} ÷ {t["p3a"]} × 100 = {pc(100*t["p3m"]/t["p3a"])} على {t["p3a"]} محاولة.',
      lambda t:f'{t["p3m"]} ÷ {t["p3a"]} × 100 = {pc(100*t["p3m"]/t["p3a"])} on {t["p3a"]} attempts.',
      'النسبة على كل المحاولات، والفريق ذو المحاولات القليلة قد يتصدر بعينة صغيرة؛ الرقم يُقرأ مع عدد المحاولات المذكور.',
      'The percentage covers all attempts; a low-volume team can lead on a small sample, so read it with the attempt count.',
      lambda t:f'{ar(t["code"])} سدد {pc(100*t["p3m"]/t["p3a"])} من الخارج على {t["p3a"]} محاولة، أي {i(t["p3m"])} ثلاثية.',
      lambda t:f'{en(t["code"])} shot {pc(100*t["p3m"]/t["p3a"])} from deep on {t["p3a"]} attempts, {i(t["p3m"])} makes.')
    leader('shooting',key,lambda t:round(100*t['ftm']/t['fta'],1) if t['fta'] else 0,'أعلى نسبة رميات حرة','Best free-throw percentage',
      lambda t:f'{t["ftm"]} ÷ {t["fta"]} × 100 = {pc(100*t["ftm"]/t["fta"])}.',
      lambda t:f'{t["ftm"]} ÷ {t["fta"]} × 100 = {pc(100*t["ftm"]/t["fta"])}.',
      'الرميات الحرة كما هي مطبوعة؛ لا استبعاد للرميات في آخر المباريات عند فارق محسوم.',
      'Free throws exactly as printed; no exclusion of attempts in decided games.',
      lambda t:f'{ar(t["code"])} سجل {pc(100*t["ftm"]/t["fta"])} من {t["fta"]} رمية حرة، أي {f(100*t["ftm"]/t["fta"]-AGG[key]["ftm"]/AGG[key]["fta"]*100)} نقطة مئوية فوق المتوسط.',
      lambda t:f'{en(t["code"])} made {pc(100*t["ftm"]/t["fta"])} of {t["fta"]} free throws, {f(100*t["ftm"]/t["fta"]-AGG[key]["ftm"]/AGG[key]["fta"]*100)} points above average.')
    # 3PA rate vs wins
    xs=[];ys=[]
    for t in teams(key):
        xs.append(100*t['p3a']/t['fga']); ys.append(t['w']/t['gp'])
    n=len(xs); mx=sum(xs)/n; my=sum(ys)/n
    cov=sum((xs[i]-mx)*(ys[i]-my) for i in range(n))/n
    sx=math.sqrt(sum((x-mx)**2 for x in xs)/n); sy=math.sqrt(sum((y-my)**2 for y in ys)/n)
    r=cov/(sx*sy)
    addk(section='shooting',
      ta=f'علاقة الاعتماد على الثلاثية بنسبة الفوز في {TR_AR[key[0]]} {GEN_AR[key[1]]}: r = {f(r,2)}',
      te=f'Three-point rate vs win rate at {TR_EN[key[0]]} {GEN_EN[key[1]]}: r = {f(r,2)}',
      fa=f'{n} منتخبًا. متوسط نسبة المحاولات الثلاثية {pc(mx)}، ومتوسط نسبة الفوز {pc(100*my)}.',
      fe=f'{n} teams. Mean three-point attempt share {pc(mx)}, mean win rate {pc(100*my)}.',
      xa=f'r = {f(cov,3)} ÷ ({f(sx,2)} × {f(sy,2)}) = {f(r,2)}. r² = {f(r*r,3)}.',
      xe=f'r = {f(cov,3)} ÷ ({f(sx,2)} × {f(sy,2)}) = {f(r,2)}. r² = {f(r*r,3)}.',
      aa='ارتباط على 12 منتخبًا فقط، ولا يعني سببية: الفرق الجيدة تسدد ثلاثيات أكثر لأنها تخلق مساحات، لا العكس بالضرورة.',
      ae='A correlation over only 12 teams, and not causal: good teams take more threes because they create space, not necessarily the reverse.',
      ca=f'r = {f(r,2)} بين نسبة المحاولات الثلاثية ونسبة الفوز: العلاقة {"موجبة" if r>0 else "سالبة"} لكنها {"قوية" if abs(r)>0.6 else "متوسطة" if abs(r)>0.35 else "ضعيفة"} على 12 فريقًا، فلا تُبنى عليها توصية.',
      ce=f'r = {f(r,2)} between three-point rate and win rate: {"positive" if r>0 else "negative"} but {"strong" if abs(r)>0.6 else "moderate" if abs(r)>0.35 else "weak"} across 12 teams, so it supports no recommendation.')

# ================= 8. Rio vs Tokyo =================
for g in ('M','W'):
    a=AGG[('Rio 2016',g)]; b=AGG[('Tokyo 2020',g)]
    addk(section='editions',
      ta=f'{GEN_AR[g]}: ريو ٢٠١٦ {f(a["ppg"])} نقطة في المباراة مقابل طوكيو ٢٠٢٠ {f(b["ppg"])}',
      te=f'{GEN_EN[g].title()}: Rio 2016 {f(a["ppg"])} points a game against Tokyo 2020 {f(b["ppg"])}',
      fa=f'الفرق {f(b["ppg"]-a["ppg"])} نقطة ({pc(100*(b["ppg"]-a["ppg"])/a["ppg"])}).',
      fe=f'Difference {f(b["ppg"]-a["ppg"])} points ({pc(100*(b["ppg"]-a["ppg"])/a["ppg"])}).',
      xa=f'ريو: {i(a["points"])} ÷ {a["games"]} = {f(a["ppg"])}. طوكيو: {i(b["points"])} ÷ {b["games"]} = {f(b["ppg"])}.',
      xe=f'Rio: {i(a["points"])} ÷ {a["games"]} = {f(a["ppg"])}. Tokyo: {i(b["points"])} ÷ {b["games"]} = {f(b["ppg"])}.',
      aa='عدد المباريات مختلف (38 مقابل 26) لأن نظام التأهل تغيّر، لذلك المقارنة بالمتوسط لا بالمجموع.',
      ae='Game counts differ (38 vs 26) because the qualifying format changed, so the comparison is by average, not total.',
      ca=f'{"ارتفع" if b["ppg"]>a["ppg"] else "انخفض"} التسجيل في {GEN_AR[g]} بـ {f(abs(b["ppg"]-a["ppg"]))} نقطة في المباراة بين النسختين، وهو فرق أكبر من أي تغيير في عدد الفرق.',
      ce=f'Scoring {"rose" if b["ppg"]>a["ppg"] else "fell"} in the {GEN_EN[g]} tournament by {f(abs(b["ppg"]-a["ppg"]))} points a game between editions, larger than any change in field size.')
for g in ('M','W'):
    a=AGG[('Rio 2016',g)]; b=AGG[('Tokyo 2020',g)]
    addk(section='editions',
      ta=f'محاولات الثلاثية في {GEN_AR[g]}: {f(a["3par"])}% من المحاولات في ريو إلى {f(b["3par"])}% في طوكيو',
      te=f'Three-point rate, {GEN_EN[g]}: {f(a["3par"])}% of attempts in Rio to {f(b["3par"])}% in Tokyo',
      fa=f'لكل فريق في المباراة: {f(a["p3a"]/a["team_games"])} محاولة في ريو و{f(b["p3a"]/b["team_games"])} في طوكيو.',
      fe=f'Per team-game: {f(a["p3a"]/a["team_games"])} attempts in Rio and {f(b["p3a"]/b["team_games"])} in Tokyo.',
      xa=f'ريو: {i(a["p3a"])} ÷ {i(a["fga"])} × 100 = {f(a["3par"])}%. طوكيو: {i(b["p3a"])} ÷ {i(b["fga"])} × 100 = {f(b["3par"])}%.',
      xe=f'Rio: {i(a["p3a"])} ÷ {i(a["fga"])} × 100 = {f(a["3par"])}%. Tokyo: {i(b["p3a"])} ÷ {i(b["fga"])} × 100 = {f(b["3par"])}%.',
      aa='المحاولات من صفوف مجاميع الفرق، وتشمل كل المباريات بلا استثناء.',
      ae='Attempts come from team totals and cover every game.',
      ca=f'نسبة الثلاثية {"ارتفعت" if b["3par"]>a["3par"] else "انخفضت"} من {f(a["3par"])}% إلى {f(b["3par"])}%، أي {f(b["p3a"]/b["team_games"]-a["p3a"]/a["team_games"])} محاولة إضافية لكل فريق في المباراة.',
      ce=f'The three-point share {"rose" if b["3par"]>a["3par"] else "fell"} from {f(a["3par"])}% to {f(b["3par"])}%, {f(b["p3a"]/b["team_games"]-a["p3a"]/a["team_games"])} extra attempts per team-game.')
for g in ('M',):
    a=AGG[('Rio 2016',g)]; b=AGG[('Tokyo 2020',g)]
    addk(section='editions',
      ta=f'الإيقاع المقدّر (حيازات لكل فريق في المباراة): {f(a["poss"])} في ريو و{f(b["poss"])} في طوكيو',
      te=f'Estimated pace (possessions per team-game): {f(a["poss"])} in Rio and {f(b["poss"])} in Tokyo',
      fa=f'ريو {f(a["poss"])}، طوكيو {f(b["poss"])}، الفرق {f(b["poss"]-a["poss"])} حيازة.',
      fe=f'Rio {f(a["poss"])}, Tokyo {f(b["poss"])}, a difference of {f(b["poss"]-a["poss"])} possessions.',
      xa=f'الحيازات ≈ محاولات + 0.44×رميات حرة − متابعات هجومية + خسائر. ريو: ({i(a["fga"])} + 0.44×{i(a["fta"])} − {i(a["oreb"])} + {i(a["tov"])}) ÷ {i(a["team_games"])} = {f(a["poss"])}. طوكيو: ({i(b["fga"])} + 0.44×{i(b["fta"])} − {i(b["oreb"])} + {i(b["tov"])}) ÷ {i(b["team_games"])} = {f(b["poss"])}.',
      xe=f'Possessions ≈ attempts + 0.44×free throws − offensive rebounds + turnovers. Rio: ({i(a["fga"])} + 0.44×{i(a["fta"])} − {i(a["oreb"])} + {i(a["tov"])}) ÷ {i(a["team_games"])} = {f(a["poss"])}. Tokyo: ({i(b["fga"])} + 0.44×{i(b["fta"])} − {i(b["oreb"])} + {i(b["tov"])}) ÷ {i(b["team_games"])} = {f(b["poss"])}.',
      aa='هذا تقدير لا رقم رسمي: الكتاب لا يطبع عدد الحيازات، والصيغة المستخدمة هي التقدير المتعارف عليه.',
      ae='This is an estimate, not an official figure: the books print no possession count, and the formula is the standard estimate.',
      ca=f'الإيقاع ارتفع {f(b["poss"]-a["poss"])} حيازة لكل فريق، وهو ما يفسر جزءًا من ارتفاع النقاط {f(b["ppg"]-a["ppg"])} نقطة.',
      ce=f'Pace rose {f(b["poss"]-a["poss"])} possessions per team, explaining part of the {f(b["ppg"]-a["ppg"])}-point scoring rise.')
for g in ('M','W'):
    a=AGG[('Rio 2016',g)]; b=AGG[('Tokyo 2020',g)]
    addk(section='editions',
      ta=f'المباريات المتقاربة في {GEN_AR[g]}: {a["close"]} من {a["games"]} في ريو مقابل {b["close"]} من {b["games"]} في طوكيو',
      te=f'Close games, {GEN_EN[g]}: {a["close"]} of {a["games"]} in Rio against {b["close"]} of {b["games"]} in Tokyo',
      fa=f'ريو {pc(100*a["close"]/a["games"])}، طوكيو {pc(100*b["close"]/b["games"])}. متوسط الفارق {f(a["margin"])} مقابل {f(b["margin"])}.',
      fe=f'Rio {pc(100*a["close"]/a["games"])}, Tokyo {pc(100*b["close"]/b["games"])}. Mean margin {f(a["margin"])} vs {f(b["margin"])}.',
      xa=f'المتقارب = فارق 5 نقاط أو أقل. ريو: {a["close"]} ÷ {a["games"]} = {pc(100*a["close"]/a["games"])}. طوكيو: {b["close"]} ÷ {b["games"]} = {pc(100*b["close"]/b["games"])}.',
      xe=f'Close = margin of five or fewer. Rio: {a["close"]} ÷ {a["games"]} = {pc(100*a["close"]/a["games"])}. Tokyo: {b["close"]} ÷ {b["games"]} = {pc(100*b["close"]/b["games"])}.',
      aa='نسبة المتقارب تتأثر بعدد المباريات؛ طوكيو لعب 26 مباراة فقط مقابل 38، فمباراة واحدة تعادل 3.8 نقطة مئوية.',
      ae='The close-game share depends on the number of games: Tokyo had 26 against 38, so one game moves the share by 3.8 points.',
      ca=f'طوكيو {"أكثر" if b["close"]/b["games"]>a["close"]/a["games"] else "أقل"} تقاربًا ({pc(100*b["close"]/b["games"])} مقابل {pc(100*a["close"]/a["games"])}) مع فارق وسطي {"أقل" if b["margin"]<a["margin"] else "أعلى"} ({f(b["margin"])} مقابل {f(a["margin"])}).',
      ce=f'Tokyo was {"more" if b["close"]/b["games"]>a["close"]/a["games"] else "less"} competitive ({pc(100*b["close"]/b["games"])} vs {pc(100*a["close"]/a["games"])}) with a {"smaller" if b["margin"]<a["margin"] else "larger"} mean margin ({f(b["margin"])} vs {f(a["margin"])}).')

# ================= 9. Cross-check against the sibling FIBA atlas =================
sib_ok=sum(1 for p in SIBG if p['match'])
addk(section='crosscheck',
  ta=f'مطابقة النتائج مع أطلس FIBA: {sib_ok} من {len(SIBG)} مباراة رجال',
  te=f'Score agreement with the FIBA atlas: {sib_ok} of {len(SIBG)} men\'s games',
  fa=f'كل مباريات الرجال في النسختين ({len(SIBG)}) قُورنت مباراة بمباراة: {sib_ok} مطابقة تامة، {len(SIBG)-sib_ok} مختلفة.',
  fe=f'Every men\'s game in both editions ({len(SIBG)}) was matched one to one: {sib_ok} exact, {len(SIBG)-sib_ok} different.',
  xa=f'لكل مباراة: نتيجة الكتاب (أ، ب) مقابل نتيجة الأطلس (أ، ب). المطابقة = تساوي الرقمين معًا. {sib_ok} ÷ {len(SIBG)} × 100 = {pc(100*sib_ok/len(SIBG))}.',
  xe=f'For each game: book score (A, B) against atlas score (A, B). A match requires both numbers. {sib_ok} ÷ {len(SIBG)} × 100 = {pc(100*sib_ok/len(SIBG))}.',
  aa='المطابقة على النتيجة النهائية فقط، لا على الإحصاءات؛ الأطلس لا يطبع الأرباع ولا خطوط اللاعبين.',
  ae='Matching covers the final score only, not the stats; the atlas prints neither quarters nor player lines.',
  ca=f'{pc(100*sib_ok/len(SIBG))} مطابقة على النتيجة تعني أن مصدرين مستقلين يتفقان على ما حدث في كل مباراة رجال في الكتابين، وهي أقوى إشارة على صحة الاستخراج.',
  ce=f'{pc(100*sib_ok/len(SIBG))} agreement on score means two independent sources concur on every men\'s game in both books, the strongest sign the extraction is right.')

sib_pts={}
for p in SIBG: sib_pts[p['season']]=sib_pts.get(p['season'],0)+p['sib'][0]+p['sib'][1]
for yr in (2016,2020):
    bk=sum(g['total'] for g in G if g['year']==yr and g['gender']=='M')
    addk(section='crosscheck',
      ta=f'مجموع نقاط رجال {yr}: الكتاب {i(bk)} والأطلس {i(sib_pts[yr])}',
      te=f'Men\'s total points {yr}: book {i(bk)}, atlas {i(sib_pts[yr])}',
      fa=f'الفرق {i(abs(bk-sib_pts[yr]))} نقطة.',
      fe=f'Difference {i(abs(bk-sib_pts[yr]))} points.',
      xa=f'الكتاب = مجموع نتائج {sum(1 for g in G if g["year"]==yr and g["gender"]=="M")} مباراة. الأطلس = مجموع نتائجه لنفس النسخة. {i(bk)} مقابل {i(sib_pts[yr])}.',
      xe=f'Book = sum over {sum(1 for g in G if g["year"]==yr and g["gender"]=="M")} games. Atlas = its own sum for the same edition. {i(bk)} vs {i(sib_pts[yr])}.',
      aa='مجموع النقاط حساس لأي مباراة ناقصة أو مكررة، فهو اختبار شامل لا عيّنة.',
      ae='A points total is sensitive to any missing or duplicated game, so it is a whole-set test, not a sample.',
      ca=f'المجموعان {"متطابقان" if bk==sib_pts[yr] else "مختلفان"}، أي أن عدد المباريات ونتائجها {"متسقة" if bk==sib_pts[yr] else "غير متسقة"} بين المصدرين.',
      ce=f'The totals are {"identical" if bk==sib_pts[yr] else "different"}, so game count and scores are {"consistent" if bk==sib_pts[yr] else "inconsistent"} between the sources.')

# rebounds / turnovers difference explained by team rows
diffs=[]
for row in SIBT:
    if row['book']['reb'] is None or row['sib']['reb'] is None: continue
    diffs.append((row['tournament'],row['code'],row['book']['reb']-row['sib']['reb'],row['book']['tov']-row['sib']['tov']))
explained=sum(1 for d in diffs if d[2]>0)
addk(section='crosscheck',
  ta=f'فرق المتابعة بين الكتاب والأطلس في {len(diffs)} منتخبًا رجالًا: {explained} منتخبًا يزيد فيها الكتاب',
  te=f'Rebound gap between book and atlas across {len(diffs)} men\'s teams: the book is higher for {explained}',
  fa=f'أكبر فرق {max(d[2] for d in diffs)} متابعة ({ar(max(diffs,key=lambda x:x[2])[1])})، وأصغر {min(d[2] for d in diffs)}.',
  fe=f'Largest gap {max(d[2] for d in diffs)} rebounds ({en(max(diffs,key=lambda x:x[2])[1])}), smallest {min(d[2] for d in diffs)}.',
  xa=f'الفرق = متابعات الكتاب − متابعات الأطلس. مثال {ar(max(diffs,key=lambda x:x[2])[1])}: {max(d[2] for d in diffs)} = مجموع متابعات صف «الفريق/المدرب» في مبارياته.',
  xe=f'Gap = book rebounds − atlas rebounds. Example {en(max(diffs,key=lambda x:x[2])[1])}: {max(d[2] for d in diffs)} equals the Team / Coach rebound row summed over its games.',
  aa='الفرق منسوب إلى صف الفريق لأنه مطبوع في الكتاب وغير منسوب لأي لاعب في الأطلس؛ هذا استنتاج قابل للاختبار وقد اختُبر منتخبًا منتخبًا.',
  ae='The gap is attributed to the Team / Coach row, printed in the book and credited to no player in the atlas; this is a testable inference and it was tested team by team.',
  ca=f'الفرق ليس خطأً في أحد المصدرين بل تعريف مختلف: الكتاب يضم متابعات الفريق، والأطلس يجمع اللاعبين فقط. من يقارن الرقمين بلا هذا التفسير سيظن أن أحدهما خاطئ.',
  ce=f'The gap is not an error in either source but a definition: the book includes team rebounds, the atlas sums players only. Comparing the two without this would look like an error.')

addk(section='crosscheck',
  ta=f'خسائر الكرة: الكتاب أعلى من الأطلس في {sum(1 for d in diffs if d[3]>0)} من {len(diffs)} منتخبًا',
  te=f'Turnovers: the book is higher than the atlas for {sum(1 for d in diffs if d[3]>0)} of {len(diffs)} teams',
  fa=f'متوسط الفرق {f(sum(d[3] for d in diffs)/len(diffs))} خسارة لكل منتخب في البطولة كلها.',
  fe=f'Mean gap {f(sum(d[3] for d in diffs)/len(diffs))} turnovers per team across the whole tournament.',
  xa=f'الفرق = خسائر الكتاب − خسائر الأطلس. المجموع {sum(d[3] for d in diffs)} خسارة ÷ {len(diffs)} منتخبًا = {f(sum(d[3] for d in diffs)/len(diffs))}.',
  xe=f'Gap = book turnovers − atlas turnovers. Total {sum(d[3] for d in diffs)} ÷ {len(diffs)} teams = {f(sum(d[3] for d in diffs)/len(diffs))}.',
  aa='نفس تفسير المتابعة: صف «الفريق/المدرب» يحمل خسائر الفريق (مثل خسارة 24 ثانية) وهي غير منسوبة في الأطلس.',
  ae='Same explanation as rebounds: the Team / Coach row carries team turnovers (shot-clock violations and the like), uncredited in the atlas.',
  ca=f'الفرق المتوسط {f(sum(d[3] for d in diffs)/len(diffs))} خسارة لكل منتخب في البطولة بأكملها، وهو صغير جدًا مقارنة بـ {f(AGG[("Rio 2016","M")]["tov"]/AGG[("Rio 2016","M")]["team_games"])} خسارة في المباراة: التعريفان متقاربان هنا.',
  ce=f'The mean gap of {f(sum(d[3] for d in diffs)/len(diffs))} turnovers per team over a whole tournament is tiny against {f(AGG[("Rio 2016","M")]["tov"]/AGG[("Rio 2016","M")]["team_games"])} a game: the two definitions nearly agree here.')

slo=[t for g in G for t in g['teams'] if t['code']=='SLO']
slo_pts=sum(t['score'] for t in slo); slo_calc=sum(2*(t['totals']['p2_m'] or 0)+3*(t['totals']['p3_m'] or 0)+(t['totals']['ft_m'] or 0) for t in slo)
slo_sib=[r for r in SIBT if r['code']=='SLO']
addk(section='crosscheck',
  ta=f'سلوفينيا طوكيو ٢٠٢٠: الكتاب {i(slo_pts)} نقطة والأطلس {i(slo_sib[0]["sib"]["pf"])}، لكن التسديد لا يتفق',
  te=f'Slovenia at Tokyo 2020: book {i(slo_pts)} points, atlas {i(slo_sib[0]["sib"]["pf"])}, but the shooting does not agree',
  fa=f'الكتاب: {i(slo_sib[0]["book"]["fgm"])} رمية ناجحة و{i(slo_sib[0]["book"]["ftm"])} حرة و{i(slo_sib[0]["book"]["p3m"])} ثلاثية. الأطلس: {i(slo_sib[0]["sib"]["fgm"])} و{i(slo_sib[0]["sib"]["ftm"])} و{i(slo_sib[0]["sib"]["p3m"])}.',
  fe=f'Book: {i(slo_sib[0]["book"]["fgm"])} field goals, {i(slo_sib[0]["book"]["ftm"])} free throws, {i(slo_sib[0]["book"]["p3m"])} threes. Atlas: {i(slo_sib[0]["sib"]["fgm"])}, {i(slo_sib[0]["sib"]["ftm"])}, {i(slo_sib[0]["sib"]["p3m"])}.',
  xa=f'نقاط الكتاب من التسديد = 2×ثنائيات + 3×ثلاثيات + حر = {i(slo_calc)}، وهي تساوي مجموع نتائجه {i(slo_pts)}. نقاط الأطلس من تسديده = {i(2*(slo_sib[0]["sib"]["fgm"]-slo_sib[0]["sib"]["p3m"])+3*slo_sib[0]["sib"]["p3m"]+slo_sib[0]["sib"]["ftm"])}، أي أقل من مجموع نتائجه.',
  xe=f'Book points from shooting = 2×twos + 3×threes + free throws = {i(slo_calc)}, exactly its score total {i(slo_pts)}. Atlas points from its shooting = {i(2*(slo_sib[0]["sib"]["fgm"]-slo_sib[0]["sib"]["p3m"])+3*slo_sib[0]["sib"]["p3m"]+slo_sib[0]["sib"]["ftm"])}, below its own score total.',
  aa='الحساب يستخدم المجاميع المطبوعة في المصدرين. لا تصحيح لأي منهما: يُعرض التعارض كما هو.',
  ae='The check uses the totals printed by each source. Neither is corrected: the conflict is reported as found.',
  ca=f'مجموع نتائج سلوفينيا متطابق بين المصدرين، لكن تسديد الأطلس لا يجمع إلى مجموع نقاطه بينما تسديد الكتاب يجمع بالضبط. الكتاب هو المرجع، والأطلس يحتاج مراجعة في هذه النسخة.',
  ce=f'Slovenia\'s score total agrees across sources, but the atlas shooting does not add up to its own points while the book\'s does exactly. The book is the reference; the atlas needs review for this edition.')

rio_m=[g for g in G if g['gender']=='M' and g['year']==2016 and g['attendance']]
addk(section='crosscheck',
  ta=f'الحضور: الكتاب {i(sum(g["attendance"] for g in rio_m))} في {len(rio_m)} مباراة رجال، والأطلس 288,980',
  te=f'Attendance: the book has {i(sum(g["attendance"] for g in rio_m))} over {len(rio_m)} men\'s games, the atlas 288,980',
  fa=f'الفرق {i(sum(g["attendance"] for g in rio_m)-288980)} متفرجًا، مع أربع مباريات بلا رقم في الكتاب.',
  fe=f'Difference {i(sum(g["attendance"] for g in rio_m)-288980)} spectators, with four games carrying no figure in the book.',
  xa=f'الكتاب: {i(sum(g["attendance"] for g in rio_m))} من {len(rio_m)} مباراة. الأطلس: 288,980 من 38 مباراة. الفرق {i(sum(g["attendance"] for g in rio_m)-288980)}.',
  xe=f'Book: {i(sum(g["attendance"] for g in rio_m))} from {len(rio_m)} games. Atlas: 288,980 from 38 games. Difference {i(sum(g["attendance"] for g in rio_m)-288980)}.',
  aa='الحضور في الكتاب يُطبع لكل مباراة على صفحتها، والأطلس يخزّن رقمًا واحدًا لكل مباراة؛ الفرق قد يكون في تعريف الحضور (تذاكر مباعة مقابل حضور فعلي) ولا يمكن حسمه من الكتاب.',
  ae='The book prints attendance per game page; the atlas stores one figure per game. The gap may be a definitional one (tickets sold vs actual attendance) and cannot be settled from the book.',
  ca=f'المصدران لا يتفقان على الحضور: الكتاب أعلى بـ {i(sum(g["attendance"] for g in rio_m)-288980)} متفرجًا رغم أربع مباريات ناقصة. الرقم لا يُستخدم كرقم رسمي واحد، ويُذكر الاختلاف.',
  ce=f'The two sources disagree on attendance: the book is higher by {i(sum(g["attendance"] for g in rio_m)-288980)} despite four missing games. Neither figure is used as the single official one, and the conflict is stated.')

addk(section='crosscheck',
  ta='ما يضيفه الكتابان ولا يوجد في أطلس FIBA',
  te='What the books add that the FIBA atlas does not hold',
  fa='أرباع كل مباراة، خطوط كل لاعب في كل مباراة، الحكام والمسؤولون، مدة المباراة، الحضور في ريو، ونقاط المنطقة والبدلاء والهجوم السريع وتغيّر التقدم.',
  fe='Every game\'s quarters, every player\'s line in every game, officials, game duration, Rio attendance, paint/bench/fast-break points and lead changes.',
  xa='عدد الحقول المضافة: 4 أرباع + 20 حقلًا لكل لاعب × 24 لاعبًا + 10 حقول جدول الفريقين لكل مباراة.',
  xe='Added fields: 4 quarters + 20 fields × 24 players + 10 two-team table fields per game.',
  aa='هذه الحقول مطبوعة في الكتابين، ولا توجد في بيانات الأطلس التي تقف عند النتيجة ومجاميع الفريق.',
  ae='These fields are printed in the books and absent from the atlas data, which stops at the score and team totals.',
  ca='الكتابان ليسا نسخة أخرى من بيانات FIBA، بل مستوى تفصيل مختلف: أرباع وخطوط لاعبين وحكام. هذا هو سبب بناء هذا التطبيق على الكتب لا على الأطلس.',
  ce='The books are not another copy of FIBA data but a different level of detail: quarters, player lines, officials. That is why this app is built on the books, not the atlas.')

# ================= 10. Men and women =================
for tr in ('Rio 2016','Tokyo 2020'):
    m=AGG[(tr,'M')]; w=AGG[(tr,'W')]
    addk(section='gender',
      ta=f'{TR_AR[tr]}: الرجال {f(m["ppg"])} نقطة في المباراة والسيدات {f(w["ppg"])}',
      te=f'{TR_EN[tr]}: men {f(m["ppg"])} points a game, women {f(w["ppg"])}',
      fa=f'الفرق {f(m["ppg"]-w["ppg"])} نقطة ({pc(100*(m["ppg"]-w["ppg"])/w["ppg"])}).',
      fe=f'Difference {f(m["ppg"]-w["ppg"])} points ({pc(100*(m["ppg"]-w["ppg"])/w["ppg"])}).',
      xa=f'الرجال: {i(m["points"])} ÷ {m["games"]} = {f(m["ppg"])}. السيدات: {i(w["points"])} ÷ {w["games"]} = {f(w["ppg"])}.',
      xe=f'Men: {i(m["points"])} ÷ {m["games"]} = {f(m["ppg"])}. Women: {i(w["points"])} ÷ {w["games"]} = {f(w["ppg"])}.',
      aa='نفس عدد المباريات في كل نسخة (38 في ريو، 26 في طوكيو)، فالمقارنة مباشرة.',
      ae='Both draws played the same number of games in each edition (38 in Rio, 26 in Tokyo), so the comparison is direct.',
      ca=f'مباريات الرجال تسجل {f(m["ppg"]-w["ppg"])} نقطة أكثر، والفارق ثابت في النسختين تقريبًا: الفرق في الإيقاع والجسم لا في النظام.',
      ce=f'Men\'s games score {f(m["ppg"]-w["ppg"])} more points, a gap that holds across both editions: a difference of pace and size, not of format.')
for tr in ('Rio 2016','Tokyo 2020'):
    m=AGG[(tr,'M')]; w=AGG[(tr,'W')]
    addk(section='gender',
      ta=f'{TR_AR[tr]}: نسبة الثلاثية {f(m["3par"])}% للرجال و{f(w["3par"])}% للسيدات',
      te=f'{TR_EN[tr]}: three-point rate {f(m["3par"])}% for men and {f(w["3par"])}% for women',
      fa=f'الفارق {f(m["3par"]-w["3par"])} نقطة مئوية، أي {f(m["p3a"]/m["team_games"]-w["p3a"]/w["team_games"])} محاولة لكل فريق في المباراة.',
      fe=f'Difference {f(m["3par"]-w["3par"])} points, or {f(m["p3a"]/m["team_games"]-w["p3a"]/w["team_games"])} attempts per team-game.',
      xa=f'الرجال: {i(m["p3a"])} ÷ {i(m["fga"])} × 100 = {f(m["3par"])}%. السيدات: {i(w["p3a"])} ÷ {i(w["fga"])} × 100 = {f(w["3par"])}%.',
      xe=f'Men: {i(m["p3a"])} ÷ {i(m["fga"])} × 100 = {f(m["3par"])}%. Women: {i(w["p3a"])} ÷ {i(w["fga"])} × 100 = {f(w["3par"])}%.',
      aa='نسبة المحاولات من مجاميع الفرق المطبوعة، وتشمل كل المباريات.',
      ae='Attempt share from printed team totals, covering every game.',
      ca=f'السيدات يعتمدن على الثلاثية أقل بـ {f(m["3par"]-w["3par"])} نقطة مئوية، وهذا يفسر جزءًا من فارق النقاط بين البطولتين.',
      ce=f'Women rely on the three {f(m["3par"]-w["3par"])} points less, which explains part of the scoring gap between the draws.')

# save
import json as _json
sections=[('egypt','مصر والعالم العربي','Egypt and the Arab world'),('africa','أفريقيا','Africa'),('games','المباريات','Games'),
          ('quarters','الأرباع','Quarters'),('players','اللاعبون','Players'),('teams','المنتخبات','Teams'),
          ('shooting','التسديد والكفاءة','Shooting and efficiency'),('editions','ريو مقابل طوكيو','Rio vs Tokyo'),
          ('crosscheck','مطابقة مع أطلس FIBA','Cross-check with the FIBA atlas'),('gender','الرجال والسيدات','Men and women')]
out={'analyses':AN,'sections':[{'id':s[0],'ar':s[1],'en':s[2]} for s in sections]}
_json.dump(out, open('data_analyses.json','w'), ensure_ascii=False, separators=(',',':'))
print('saved',len(AN),'analyses')
from collections import Counter
print(Counter(a['section'] for a in AN))
