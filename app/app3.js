/* app3.js — simulation, analyses, sources, boot. */
function simTeams(){const d=DRAWS[SIM.d];return teamsOf(d)}
function renderSimulation(){
  const box=document.getElementById('screen-simulation');
  const d=DRAWS[SIM.d], ts=simTeams();
  if(!SIM.team||!ts.find(x=>x.code===SIM.team))SIM.team=ts[0].code;
  if(!SIM.opp||!ts.find(x=>x.code===SIM.opp)||SIM.opp===SIM.team)SIM.opp=ts.find(x=>x.code!==SIM.team).code;
  const A=teamRow(d,SIM.team), B=teamRow(d,SIM.opp);
  const ppgA=A.pts_for/A.gp, ppgB=B.pts_for/B.gp, conA=A.pts_against/A.gp, conB=B.pts_against/B.gp;
  const possA=(A.fga+0.44*A.fta-A.oreb+A.tov)/A.gp, possB=(B.fga+0.44*B.fta-B.oreb+B.tov)/B.gp;
  const pppA=A.pts_for/A.gp/possA, pppB=B.pts_for/B.gp/possB;
  const projA=(ppgA+conB)/2, projB=(ppgB+conA)/2;
  const projA2=possA*(B.pts_against/B.gp/possB), projB2=possB*(A.pts_against/A.gp/possA);
  const meet=G.filter(g=>g.tournament===d.t&&g.gender===d.g&&[g.teams[0].code,g.teams[1].code].sort().join()===[SIM.team,SIM.opp].sort().join());
  const real=meet.length?meet[0]:null;
  const realA=real?(real.teams[0].code===SIM.team?real.teams[0].score:real.teams[1].score):null;
  const realB=real?(real.teams[0].code===SIM.opp?real.teams[0].score:real.teams[1].score):null;
  const target=SIM.target||90, dE=SIM.efg||0;
  const efgA=100*(A.fgm+0.5*A.p3m)/A.fga;
  const dPts=possA*2*dE/100;
  const needEfg=efgA+((target-projA2)/(possA*2))*100;
  const lead=Math.max(1,Math.min(29,SIM.lead||8));
  const all=[];G.forEach(g=>{const a=g.teams[0],b=g.teams[1];const a3=a.quarters.slice(0,3).reduce((x,y)=>x+y,0),b3=b.quarters.slice(0,3).reduce((x,y)=>x+y,0);
    if(a3===b3)return;const lead3=Math.abs(a3-b3);const leaderWon=(a3>b3&&a.score>b.score)||(b3>a3&&b.score>a.score);all.push({lead:lead3,leaderWon})});
  const bins=[];for(let lo=1;lo<=25;lo+=5){const set=all.filter(x=>x.lead>=lo&&x.lead<lo+5);bins.push({lo,hi:lo+4,n:set.length,rate:set.length?100*set.filter(x=>x.leaderWon).length/set.length:null})}
  const bin=bins.find(b=>lead>=b.lo&&lead<=b.hi)||bins[bins.length-1];
  const rate=bin&&bin.rate!=null?bin.rate:null;
  const need90=(function(){for(let L=1;L<=40;L++){const set=all.filter(x=>x.lead>=L);if(set.length>=8&&100*set.filter(x=>x.leaderWon).length/set.length>=90)return L}return null})();
  box.innerHTML=`
  <div class="card">
    <div class="tools">
      <select id="sim-d">${DRAWS.map((x,i)=>`<option value="${i}" ${i===SIM.d?'selected':''}>${drawName(x)}</option>`).join('')}</select>
      <select id="sim-t">${ts.map(x=>`<option value="${x.code}" ${x.code===SIM.team?'selected':''}>${code(x.code)}</option>`).join('')}</select>
      <select id="sim-o">${ts.filter(x=>x.code!==SIM.team).map(x=>`<option value="${x.code}" ${x.code===SIM.opp?'selected':''}>${code(x.code)}</option>`).join('')}</select>
    </div>
    <h2>${t('محاكاة ١ — توقع نتيجة مواجهة بين فريقين','Simulation 1 — projecting a head-to-head score')}</h2>
    ${expl('sim1')}
    <div class="simout">
      <div class="simval"><div class="l">${code(SIM.team)} — ${t('متوقع','projected')}<span class="tag p">${t('متوقع','projected')}</span></div><div class="v">${nf(projA,1)}</div></div>
      <div class="simval"><div class="l">${code(SIM.opp)} — ${t('متوقع','projected')}<span class="tag p">${t('متوقع','projected')}</span></div><div class="v">${nf(projB,1)}</div></div>
      <div class="simval"><div class="l">${t('الفعلي في الكتاب','Actual in the book')}${real?'<span class="tag m">'+t('مقيس','measured')+'</span>':''}</div><div class="v">${real?realA+'–'+realB:'—'}</div></div>
      <div class="simval"><div class="l">${t('خطأ التوقع','Projection error')}</div><div class="v">${real?nf(Math.abs(projA-realA),1):'—'}</div></div>
    </div>
    <div class="formula mono">${t(`الصيغة: توقع ${code(SIM.team)} = (نقاطه ${nf(ppgA,1)} + ما يستقبله ${code(SIM.opp)} ${nf(conB,1)}) ÷ 2 = ${nf(projA,1)}. توقع ${code(SIM.opp)} = (${nf(ppgB,1)} + ${nf(conA,1)}) ÷ 2 = ${nf(projB,1)}.${real?` الفعلي ${realA}–${realB}، والخطأ ${nf(Math.abs(projA-realA),1)} نقطة.`:' الفريقان لم يلتقيا في هذه البطولة، فلا يوجد رقم فعلي للمقارنة.'}`,`Formula: ${code(SIM.team)} projection = (its ${nf(ppgA,1)} + ${code(SIM.opp)}'s conceded ${nf(conB,1)}) ÷ 2 = ${nf(projA,1)}. ${code(SIM.opp)} projection = (${nf(ppgB,1)} + ${nf(conA,1)}) ÷ 2 = ${nf(projB,1)}.${real?` Actual ${realA}–${realB}, error ${nf(Math.abs(projA-realA),1)} points.`:' The teams did not meet in this draw, so there is no actual figure to compare.'}`)}</div>
    <div class="formula mono">${t(`الحساب العكسي: للوصول إلى ${target} نقطة أمام ${code(SIM.opp)} يحتاج ${code(SIM.team)} إلى ${nf(target-projB,1)} نقطة فارق، أي ${nf((target-projB)/possA,3)} نقطة لكل حيازة.`,`Reverse: to reach ${target} points against ${code(SIM.opp)}, ${code(SIM.team)} needs a ${nf(target-projB,1)}-point edge, or ${nf((target-projB)/possA,3)} points per possession.`)}</div>
  </div>
  <div class="card">
    <h2>${t('محاكاة ٢ — أثر كفاءة التسديد على النقاط','Simulation 2 — the effect of shooting efficiency on points')}</h2>
    ${expl('sim2')}
    <div class="simout">
      <div class="simval"><div class="l">${t('الحيازات (مقيسة)','Possessions (measured)')}</div><div class="v">${nf(possA,1)}</div></div>
      <div class="simval"><div class="l">${t('eFG الحالي (مقيس)','Current eFG (measured)')}</div><div class="v">${pc(efgA)}</div></div>
      <div class="simval"><div class="l">${t('توقع الحيازات × دفاع الخصم','Possessions × opponent defence')}<span class="tag p">${t('متوقع','projected')}</span></div><div class="v">${nf(projA2,1)}</div></div>
      <div class="simval"><div class="l">${t('أثر تغيّر eFG','Effect of the eFG change')}<span class="tag p">${t('متوقع','projected')}</span></div><div class="v">${nf(dPts,1)}</div></div>
    </div>
    <div class="tools" style="margin-top:8px">
      <label class="small">${t('تغيّر eFG (نقطة مئوية)','Change in eFG (points)')} <input id="sim-efg" type="number" value="${dE}" style="width:80px"></label>
      <label class="small">${t('هدف النقاط','Target points')} <input id="sim-t1" type="number" value="${target}" style="width:90px"></label>
    </div>
    <div class="formula mono">${t(`الصيغة: ${nf(possA,1)} حيازة × ${nf(B.pts_against/B.gp/possB,3)} نقطة لكل حيازة يسمح بها ${code(SIM.opp)} = ${nf(projA2,1)}. أثر eFG = ${nf(possA,1)} × 2 × (${nf(dE,1)} ÷ 100) = ${nf(dPts,1)} نقطة. الحساب العكسي: eFG المطلوب لـ${target} نقطة = ${pc(efgA)} + ((${target} − ${nf(projA2,1)}) ÷ (${nf(possA,1)} × 2)) × 100 = ${pc(needEfg)}.`,`Formula: ${nf(possA,1)} possessions × ${nf(B.pts_against/B.gp/possB,3)} points per possession allowed by ${code(SIM.opp)} = ${nf(projA2,1)}. eFG effect = ${nf(possA,1)} × 2 × (${nf(dE,1)} ÷ 100) = ${nf(dPts,1)} points. Reverse: eFG needed for ${target} points = ${pc(efgA)} + ((${target} − ${nf(projA2,1)}) ÷ (${nf(possA,1)} × 2)) × 100 = ${pc(needEfg)}.`)}</div>
  </div>
  <div class="card">
    <h2>${t('محاكاة ٣ — احتمال الفوز من فارق الربع الثالث','Simulation 3 — win probability from the three-quarter lead')}</h2>
    ${expl('sim3')}
    <div class="tools"><label class="small">${t('الفارق بعد الثالث','Lead after Q3')} <input id="sim-lead" type="number" value="${lead}" style="width:80px"></label></div>
    <div class="simout">
      <div class="simval"><div class="l">${t('نسبة فوز المتقدم في هذه الشريحة (مقيسة)','Leader win rate in this bucket (measured)')}</div><div class="v">${rate==null?'—':pc(rate)}</div></div>
      <div class="simval"><div class="l">${t('مباريات الشريحة','Games in bucket')}</div><div class="v">${bin?bin.n:0}</div></div>
      <div class="simval"><div class="l">${t('أصغر فارق يبلغ 90%','Smallest lead reaching 90%')}</div><div class="v">${need90==null?'—':need90}</div></div>
    </div>
    <div class="formula mono">${t(`الصيغة: احتمال الفوز = فوز المتقدمين بعد الثالث ÷ مباريات الشريحة. الشريحة ${bin?bin.lo:0}–${bin?bin.hi:0}: ${bin?bin.n:0} مباراة. الحساب العكسي: أصغر فارق بلغ 90% = ${need90==null?'لا يبلغه أي فارق بعينة كافية':need90+' نقطة'}.`,`Formula: win probability = leaders-after-Q3 who won ÷ games in the bucket. Bucket ${bin?bin.lo:0}–${bin?bin.hi:0}: ${bin?bin.n:0} games. Reverse: smallest lead reaching 90% = ${need90==null?'none with a usable sample':need90+' points'}.`)}</div>
    <div class="chartbox" id="sim-chart"></div>
  </div>`;
  document.getElementById('sim-d').onchange=e=>{SIM.d=+e.target.value;SIM.team=null;SIM.opp=null;renderSimulation()};
  document.getElementById('sim-t').onchange=e=>{SIM.team=e.target.value;SIM.opp=null;renderSimulation()};
  document.getElementById('sim-o').onchange=e=>{SIM.opp=e.target.value;renderSimulation()};
  document.getElementById('sim-t1').onchange=e=>{SIM.target=+e.target.value;renderSimulation()};
  document.getElementById('sim-efg').onchange=e=>{SIM.efg=+e.target.value;renderSimulation()};
  document.getElementById('sim-lead').onchange=e=>{SIM.lead=+e.target.value;renderSimulation()};
  barChart(document.getElementById('sim-chart'),{data:bins.map(b=>({label:`${b.lo}–${b.hi}`,value:b.rate==null?0:Math.round(b.rate),color:b.lo===bin.lo?'#f0a03c':'#3fa9f5'})),w:640,h:230,fmt:v=>Math.round(v)+'%'});
}

function renderAnalyses(){
  const box=document.getElementById('screen-analyses');
  const list=ANALYSES.filter(a=>(ANF.sec==='all'||a.section===ANF.sec)&&(!ANF.q||((a.ta||'')+(a.te||'')+(a.fa||'')+(a.fe||'')).toLowerCase().includes(ANF.q.toLowerCase())));
  box.innerHTML=`
  <div class="card">
    <div class="tools">
      <button class="${ANF.sec==='all'?'on':''}" onclick="setSec('all')">${t('الكل','All')}</button>
      ${SECTIONS.map(s=>`<button class="${ANF.sec===s.id?'on':''}" onclick="setSec('${s.id}')">${s[LANG]}</button>`).join('')}
      <input id="an-q" placeholder="${t('بحث في التحليلات','Search analyses')}" value="${ANF.q.replace(/"/g,'&quot;')}" style="min-width:200px">
      <span class="pill">${list.length} / ${ANALYSES.length}</span>
    </div>
    ${expl('an_ctrl')}
    ${expl('an_screen')}
  </div>
  <div id="an-list">${list.map(a=>`
    <div class="an-card">
      <div class="hd"><span class="an-id">${a.id}</span><span class="t">${LANG==='ar'?a.ta:a.te}</span></div>
      <div class="fig">${LANG==='ar'?a.fa:a.fe}</div>
      <div class="row"><span class="lab">${t('الصيغة','Formula')}</span> ${LANG==='ar'?a.xa:a.xe}</div>
      <div class="row"><span class="lab">${t('الافتراض','Assumption')}</span> ${LANG==='ar'?a.aa:a.ae}</div>
      <div class="row"><span class="lab">${t('الاستنتاج','Conclusion')}</span> ${LANG==='ar'?a.ca:a.ce}</div>
    </div>`).join('')}</div>`;
  const q=document.getElementById('an-q');
  q.oninput=e=>{ANF.q=e.target.value;const v=e.target.value;const l=document.getElementById('an-list');
    const f=ANALYSES.filter(a=>(ANF.sec==='all'||a.section===ANF.sec)&&(!v||((a.ta||'')+(a.te||'')+(a.fa||'')+(a.fe||'')).toLowerCase().includes(v.toLowerCase())));
    l.innerHTML=f.map(a=>`<div class="an-card"><div class="hd"><span class="an-id">${a.id}</span><span class="t">${LANG==='ar'?a.ta:a.te}</span></div><div class="fig">${LANG==='ar'?a.fa:a.fe}</div><div class="row"><span class="lab">${t('الصيغة','Formula')}</span> ${LANG==='ar'?a.xa:a.xe}</div><div class="row"><span class="lab">${t('الافتراض','Assumption')}</span> ${LANG==='ar'?a.aa:a.ae}</div><div class="row"><span class="lab">${t('الاستنتاج','Conclusion')}</span> ${LANG==='ar'?a.ca:a.ce}</div></div>`).join('')};
}
function setSec(s){ANF.sec=s;renderAnalyses()}

function renderSources(){
  const box=document.getElementById('screen-sources');
  const problems=P.problems||[];
  box.innerHTML=`
  <div class="card">
    <h2>${t('المصدران','The two sources')}</h2>
    ${tbl([t('الكتاب','Book'),t('الناشر','Publisher'),t('الصفحات','Pages'),t('الرابط','URL'),t('الحقوق كما نُشرت','Rights as published')],[
      ['Rio 2016 Basketball Results Book','LA84 Foundation (digital edition)','229','<a href="https://digital.la84.org/digital/collection/p17103coll8/id/100249/" target="_blank" rel="noopener">https://digital.la84.org/digital/collection/p17103coll8/id/100249/</a>',t('«نُشر بإذن من اللجنة الأولمبية الدولية»','“Published with the permission of the International Olympic Committee”')],
      ['Tokyo 2020 Basketball Results Book','LA84 Foundation (digital edition)','209','<a href="https://digital.la84.org/digital/collection/p17103coll8/id/87374/" target="_blank" rel="noopener">https://digital.la84.org/digital/collection/p17103coll8/id/87374/</a>',t('«نُشر بإذن من اللجنة الأولمبية الدولية»','“Published with the permission of the International Olympic Committee”')],
      [t('أطلس الرجال (FIBA)','Men\'s atlas (FIBA)'),'hoopR / SportsDataverse','—','<a href="https://hoopr.sportsdataverse.org/reference/fiba_oly_competition.html" target="_blank" rel="noopener">hoopr.sportsdataverse.org</a>',t('بيانات FIBA العامة، للمقارنة فقط','Public FIBA data, used for cross-checking only')]]).replace(/&lt;/g,'<').replace(/&gt;/g,'>')}
    <div class="warnbox" style="margin-top:10px">${t('لا ينشر المصدر ترخيصًا مفتوحًا. الحقوق المطبوعة هي «نُشر بإذن من اللجنة الأولمبية الدولية»، وهي ليست ترخيص إعادة استخدام. هذا التطبيق أداة تحليل شخصية تنسب كل رقم إلى الكتاب، ولا تعيد توزيع البيانات كمنتج مستقل. راجع الشروط بنفسك قبل أي استخدام خارج هذا السياق.','The source publishes no open licence. The printed rights line is “Published with the permission of the International Olympic Committee”, which is not a reuse licence. This app is a personal analysis tool that credits every figure to the book and does not redistribute the data as a standalone product. Check the terms yourself before any use outside this context.')}</div>
    ${expl('src_table')}
  </div>
  <div class="card">
    <h2>${t('الطريقة','Method')}</h2>
    <ol class="small">
      <li>${t('تنزيل ملفَّي PDF من صفحتَي المكتبة الرقمية، ثم استخراج كل صفحة مباراة بكلماتها وإحداثياتها.','Both PDFs downloaded from the library pages, then every game page read as positioned words.')}</li>
      <li>${t('تحديد أعمدة الجدول من عناوين الصفحة نفسها (MIN، M/A، %، OR، DR، TOT، AS، TO، ST، BS، PF، FD، +/–، PTS) وإسناد كل رقم إلى عموده بالإحداثيات.','Table columns are located from the page\'s own headers (MIN, M/A, %, OR, DR, TOT, AS, TO, ST, BS, PF, FD, +/–, PTS) and each number is assigned by position.')}</li>
      <li>${t('فحص آلي لكل مباراة: مجموع الأرباع = النتيجة، مجموع اللاعبين = صف المجاميع، نقاط اللاعب = 2×ثنائيات + 3×ثلاثيات + حر.','Automated checks per game: quarter sum = final score, player sum = totals row, player points = 2×twos + 3×threes + free throws.')}</li>
      <li>${t('مقارنة كل مباريات الرجال مع أطلس FIBA، ومقارنة مجاميع المنتخبات أيضًا.','Every men\'s game compared with the FIBA atlas, and team totals as well.')}</li>
      <li>${t('لا تصحيح ولا تعبئة لأي قيمة: ما يتركه الكتاب فارغًا يظهر فارغًا ويُذكر.','No value is corrected or filled: what the book leaves blank stays blank and is reported.')}</li>
    </ol>
  </div>
  <div class="card">
    <h2>${t('مشاكل البيانات التي وُجدت في المصدر','Data problems found in the source')}</h2>
    ${expl('prob_table')}
    <div id="prob-list"></div>
  </div>
  <div class="card">
    <h2>${t('التحقق قبل التسليم','Verification before delivery')}</h2>
    <div class="okbox" id="verify-box"></div>
    ${expl('verify_box')}
  </div>`;
  const pl=document.getElementById('prob-list');
  pl.innerHTML=problems.map(p=>`<div class="an-card"><div class="hd"><span class="an-id">!</span><span class="t">${LANG==='ar'?p.ta:p.te}</span></div><div class="row">${LANG==='ar'?p.da:p.de}</div></div>`).join('');
  document.getElementById('verify-box').innerHTML=P.verifyText[LANG];
}
function renderFooter(){
  document.getElementById('footer').innerHTML=t('تطبيق تحليل بلا إنترنت. كل رقم من كتاب النتائج الرسمي المطبوع، وكل مصدر مذكور برابطه. لا طلبات شبكة عند التشغيل.','An offline analysis app. Every figure comes from the printed official results book, and every source is named with its URL. No network requests at run time.');
}
function setLang(l){LANG=l;try{localStorage.setItem('olybb.lang',l)}catch(e){}boot(true)}
function setDefaultLang(){try{localStorage.setItem('olybb.lang',LANG)}catch(e){};document.getElementById('btn-def').textContent=t('تم الحفظ','Saved')}
function go(s){SCREEN=s;boot(true)}
function boot(keep){
  document.documentElement.lang=LANG;document.documentElement.dir=LANG==='ar'?'rtl':'ltr';
  document.getElementById('title').textContent=U[LANG].title;
  document.getElementById('subtitle').textContent=U[LANG].sub;
  document.getElementById('btn-def').textContent=t('حفظ كافتراضي','Save as default');
  document.getElementById('btn-ar').className=LANG==='ar'?'on':'';document.getElementById('btn-en').className=LANG==='en'?'on':'';
  const nav=document.getElementById('nav');
  nav.innerHTML=Object.keys(U[LANG].nav).map(k=>`<button class="${SCREEN===k?'on':''}" onclick="go('${k}')">${U[LANG].nav[k]}</button>`).join('');
  document.querySelectorAll('section.screen').forEach(s=>s.classList.toggle('on',s.id==='screen-'+SCREEN));
  if(SCREEN==='overview')renderOverview();
  if(SCREEN==='series')renderSeries();
  if(SCREEN==='comparison')renderComparison();
  if(SCREEN==='simulation')renderSimulation();
  if(SCREEN==='analyses')renderAnalyses();
  if(SCREEN==='sources')renderSources();
  renderFooter();
  document.title=LANG==='ar'?'كرة السلة الأولمبية — ريو ٢٠١٦ وطوكيو ٢٠٢٠':'Olympic Basketball — Rio 2016 and Tokyo 2020';
}
window.addEventListener('DOMContentLoaded',()=>{
  const m=(location.hash||'').replace('#','').split('&');
  if(m[0]&&['overview','series','comparison','simulation','analyses','sources'].includes(m[0]))SCREEN=m[0];
  const lm=m.find(x=>x.startsWith('lang='));if(lm)LANG=lm.split('=')[1];
  const dm=m.find(x=>x.startsWith('d='));if(dm)SER.d=+dm.split('=')[1];
  boot(false);
});
