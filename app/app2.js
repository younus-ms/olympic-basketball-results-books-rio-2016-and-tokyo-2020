/* app2.js — overview, series, comparison, simulation, analyses, sources, boot. */
let SER={d:0,m:'totals'}, CMP={m:'ppg'}, ANF={sec:'all',q:''}, SIM={d:0,team:null,poss:null,efg:null,lead:8};
function h(html){return html}
function kpi(v,l){return `<div class="kpi"><div class="v">${v}</div><div class="l">${l}</div></div>`}
const NUMCELL=/^[+\-−]?[\d.,]+([–\-][\d.,]+)?%?(\/\d+)?$/;
function cell(c){
  const s=String(c);
  return NUMCELL.test(s.trim())?`<span dir="ltr">${s}</span>`:s;
}
function tbl(head,rows){return `<div class="tablewrap"><table><thead><tr>${head.map(x=>`<th>${x}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${r.map(c=>`<td class="num">${cell(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`}

function renderOverview(){
  const box=document.getElementById('screen-overview');
  const playerLines=G.length*24;
  const afr=TEAMS.filter(x=>['SEN','NGR'].includes(x.code));
  const afrW=afr.reduce((a,x)=>a+x.w,0), afrG=afr.reduce((a,x)=>a+x.gp,0);
  const ppg=DRAWS.map(d=>({label:drawName(d),value:aggOf(d).ppg,color:d.t==='Rio 2016'?'#f0a03c':'#3fa9f5'}));
  box.innerHTML=`
  <div class="kpis">
    ${kpi(ni(G.length),t('مباراة','games'))}
    ${kpi('4',t('بطولات (كتاب × جنس)','tournaments (book × draw)'))}
    ${kpi(ni(playerLines),t('خط لاعب مطبوع','printed player lines'))}
    ${kpi(`${afr.length}`,t('مشاركات أفريقية','African entries'))}
    ${kpi('0',t('مشاركات مصر','Egyptian entries'))}
    ${kpi(String(ANALYSES.length),t('تحليلًا مرقّمًا','numbered analyses'))}
  </div>
  <div class="grid2">
    <div class="card">
      <h2>${t('متوسط مجموع النقاط في المباراة','Average combined points per game')}</h2>
      <div class="chartbox" id="ov-chart"></div>
      ${expl('chart_ppg')}
    </div>
    <div class="card">
      <h2>${t('البطولات الأربع في جدول','The four draws in one table')}</h2>
      ${tbl([t('البطولة','Draw'),t('مباريات','G'),t('نقاط','Pts'),t('متوسط','Avg'),t('فارق','Margin'),t('1–5','1–5'),t('وقت إضافي','OT')],
        DRAWS.map(d=>{const a=aggOf(d);return [drawName(d),a.games,ni(a.points),nf(a.ppg),nf(a.margin),a.close,a.ot]}))}
      ${expl('table_draws')}
    </div>
  </div>
  <div class="card">
    <h2>${t('الميداليات والترتيب النهائي كما طبعه الكتاب','Medals and final ranking as the book prints them')}</h2>
    ${tbl([t('البطولة','Draw'),t('ذهبية','Gold'),t('فضية','Silver'),t('برونزية','Bronze')],
      DRAWS.map(d=>{const it=ST.find(x=>(x.book==='rio2016'?'Rio 2016':'Tokyo 2020')===d.t&&x.gender===d.g);
        const g=(m)=>{const r=it.final.find(x=>x.medal===m);return r?`${code(r.team)} (${r.wl})`:'—'};
        return [drawName(d),g('Gold'),g('Silver'),g('Bronze')]}))}
    ${expl('table_medals')}
  </div>
  <div class="card">
    <h2>${t('مصر وأفريقيا أولًا','Egypt and Africa first')}</h2>
    <div class="badbox"><b>${t('مصر: صفر','Egypt: zero')}</b> — ${t('لا مباراة مصرية في الكتابين. لم يتأهل منتخب مصر لكرة السلة في ريو ٢٠١٦ ولا طوكيو ٢٠٢٠، وليس في الكتابين أي رقم عنه.','No Egyptian game in either book. Egypt did not qualify for Rio 2016 or Tokyo 2020, and neither book holds a figure about it.')}</div>
    <p class="small" style="margin-top:10px">${t('أفريقيا ممثلة بأربع مشاركات: السنغال (سيدات ٢٠١٦)، نيجيريا (رجال ٢٠١٦)، نيجيريا (رجال وسيدات ٢٠٢٠).','Africa is represented by four entries: Senegal (women 2016), Nigeria (men 2016), Nigeria (men and women 2020).')}</p>
    ${tbl([t('المنتخب','Team'),t('البطولة','Draw'),t('ف–خ','W–L'),t('له','For'),t('عليه','Against'),t('الفارق/مباراة','Margin/g'),t('الترتيب','Rank')],
      afr.map(x=>[code(x.code),drawName({t:x.tournament,g:x.gender}),`${x.w}–${x.l}`,ni(x.pts_for),ni(x.pts_against),nf((x.pts_for-x.pts_against)/x.gp),rankOf({t:x.tournament,g:x.gender},x.code)]))}
    <p class="small">${t(`مجموع أفريقيا: ${afrW} فوز في ${afrG} مباراة. المرجع المباشر لأي مقارنة مصرية هو هذه الأرقام، لا أرقام إسبانيا أو الولايات المتحدة.`,`Africa overall: ${afrW} win in ${afrG} games. The direct reference for any Egyptian comparison is these numbers, not Spain or the United States.`)}</p>
    ${expl('overview')}
  </div>`;
  barChart(document.getElementById('ov-chart'),{data:ppg,w:620,h:250,fmt:v=>nf(v,1)});
}

function renderSeries(){
  const box=document.getElementById('screen-series');
  const d=DRAWS[SER.d]; const gs=gamesOf(d);
  const metrics=[['totals',t('مجموع نقاط المباراة','Game total points')],['margin',t('فارق المباراة','Game margin')],['cum',t('النقاط التراكمية','Cumulative points')]];
  box.innerHTML=`
  <div class="card">
    <div class="tools">
      <select id="ser-d">${DRAWS.map((x,i)=>`<option value="${i}" ${i===SER.d?'selected':''}>${drawName(x)}</option>`).join('')}</select>
      <select id="ser-m">${metrics.map(([k,l])=>`<option value="${k}" ${k===SER.m?'selected':''}>${l}</option>`).join('')}</select>
      <span class="pill">${t('كل الأرقام من صفحات المباريات','All figures from the game pages')}</span>
    </div>
    ${expl('series_ctrl')}
    <div class="chartbox" id="ser-chart"></div>
    ${expl('chart_totals')}
  </div>
  <div class="grid2">
    <div class="card">
      <h2>${t('نقاط الأرباع في البطولة','Quarter scoring in the draw')}</h2>
      <div class="chartbox" id="ser-q"></div>
      ${expl('chart_quarters')}
    </div>
    <div class="card">
      <h2>${t('توزيع الفوارق','Margin distribution')}</h2>
      <div class="chartbox" id="ser-mg"></div>
      ${expl('chart_margin')}
    </div>
  </div>
  <div class="card">
    <h2>${t('كل مباريات البطولة كما طبعها الكتاب','Every game of the draw as the book prints it')}</h2>
    <div id="ser-games"></div>
    <details class="expl"><summary>${t('شرح مبسّط','Plain explanation')}</summary><dl>
      <dt>${t('ماذا يقيس','What it measures')}</dt><dd>${t('جدول كل مباراة: التاريخ، الدور، الفريقان، النتيجة، الأرباع، الفارق، الحضور إن طُبع.','Every game: date, round, teams, score, quarters, margin, attendance when printed.')}</dd>
      <dt>${t('تشبيه من الحياة','Everyday analogy')}</dt><dd>${t('مثل سجل المباريات الرسمي في آخر الصحيفة.','The official results log at the back of the paper.')}</dd>
      <dt>${t('من أين تأتي الأرقام','Where the numbers come from')}</dt><dd>${t('سطر العنوان وصف المجاميع في صفحة كل مباراة.','The header line and totals rows of each game page.')}</dd>
      <dt>${t('لماذا يهم','Why it matters')}</dt><dd>${t('كل رقم في التطبيق يمكن تتبعه إلى صف في هذا الجدول.','Every figure in the app traces back to a row in this table.')}</dd></dl></details>
  </div>
  <div class="card" id="ser-att-card">
    <h2>${t('الحضور في ريو ٢٠١٦','Attendance at Rio 2016')}</h2>
    <div class="chartbox" id="ser-att"></div>
    ${expl('chart_att')}
  </div>`;
  document.getElementById('ser-d').onchange=e=>{SER.d=+e.target.value;renderSeries()};
  document.getElementById('ser-m').onchange=e=>{SER.m=e.target.value;renderSeries()};
  const ord=gs.slice().sort((a,b)=>a.date<b.date?-1:a.date>b.date?1:a.game_no-b.game_no);
  let cum=0;
  const pts=ord.map((g,i)=>{
    if(SER.m==='totals')return {x:i+1,y:g.total};
    if(SER.m==='margin')return {x:i+1,y:g.margin};
    cum+=g.total;return {x:i+1,y:cum};
  });
  lineChart(document.getElementById('ser-chart'),{series:[{name:metrics.find(m=>m[0]===SER.m)[1],color:'#f0a03c',points:pts}],w:900,h:280,zero:SER.m!=='cum',fmt:v=>Math.round(v)});
  const q=[0,0,0,0];gs.forEach(g=>g.teams.forEach(x=>{for(let i=0;i<4;i++)q[i]+=x.quarters[i]}));
  barChart(document.getElementById('ser-q'),{data:q.map((v,i)=>({label:'Q'+(i+1),value:v,color:'#3fa9f5'})),w:420,h:230,fmt:v=>nf(v,0)});
  const b={'1–5':0,'6–15':0,'16–25':0,'26+':0};
  gs.forEach(g=>{const m=g.margin;b[m<=5?'1–5':m<=15?'6–15':m<=25?'16–25':'26+']++});
  barChart(document.getElementById('ser-mg'),{data:Object.keys(b).map(k=>({label:k,value:b[k],color:k==='1–5'?'#43c07a':k==='26+'?'#e2574c':'#f0a03c'})),w:420,h:230});
  document.getElementById('ser-games').innerHTML=tbl([t('التاريخ','Date'),t('الدور','Round'),t('المباراة','Game'),t('النتيجة','Score'),t('الأرباع','Quarters'),t('الفارق','Margin'),t('الحضور','Attendance')],
    ord.map(g=>[g.date,(g.phase||'').replace('Preliminary Round','Prelim.'),`${code(g.teams[0].code)} — ${code(g.teams[1].code)}`,`${g.teams[0].score}–${g.teams[1].score}`,g.quarter_pairs.map(q=>q[0]+'-'+q[1]).join(', '),g.margin,g.attendance?ni(g.attendance):'—']));
  const attBox=document.getElementById('ser-att');
  const att=gs.filter(g=>g.attendance).sort((a,b)=>a.date<b.date?-1:1);
  if(!att.length){document.getElementById('ser-att-card').innerHTML=`<h2>${t('الحضور','Attendance')}</h2><div class="warnbox">${t('كتاب طوكيو ٢٠٢٠ لا يطبع أي رقم حضور: صفحة «ملخص الحضور» تحمل عناوين الجدول وسعة الصالة فقط، بلا صف واحد لأي مباراة. لا يمكن استنتاج أي رقم حضور من الكتاب.','The Tokyo 2020 book prints no attendance figures: its Attendance Summary page carries table headers and the arena capacity only, with no row for any game. No attendance figure can be derived from the book.')}</div>${expl('chart_att')}`;}
  else lineChart(attBox,{series:[{name:t('حضور','Attendance'),color:'#43c07a',points:att.map((g,i)=>({x:i+1,y:g.attendance}))}],w:900,h:230,zero:true,xfmt:v=>'#'+Math.round(v)});
}

function renderComparison(){
  const box=document.getElementById('screen-comparison');
  const metrics=[['ppg',t('متوسط مجموع النقاط','Points per game')],['efg',t('كفاءة التسديد eFG %','eFG %')],['tpar',t('نسبة الثلاثية %','Three-point rate %')],['ftr',t('نسبة الرميات الحرة %','Free-throw rate %')],['poss',t('الحيازات المقدّرة','Estimated possessions')],['margin',t('متوسط الفارق','Mean margin')],['benchShare',t('نقاط البدلاء %','Bench share %')],['paintShare',t('نقاط المنطقة %','Paint share %')]];
  const A=DRAWS.map(aggOf);
  const vals=DRAWS.map((d,i)=>A[i][CMP.m]);
  const rio=[A[0][CMP.m],A[1][CMP.m]], tok=[A[2][CMP.m],A[3][CMP.m]];
  box.innerHTML=`
  <div class="card">
    <div class="tools"><select id="cmp-m">${metrics.map(([k,l])=>`<option value="${k}" ${k===CMP.m?'selected':''}>${l}</option>`).join('')}</select>
    <span class="pill">${t('ريو مقابل طوكيو، رجال وسيدات','Rio against Tokyo, men and women')}</span></div>
    ${expl('cmp_ctrl')}
    <div class="chartbox" id="cmp-chart"></div>
    ${expl('cmp_bars')}
    <div class="chartbox" id="cmp-tbl"></div>
    ${tbl([t('المقياس','Measure'),'Rio — M','Rio — W','Tokyo — M','Tokyo — W'],[[metrics.find(m=>m[0]===CMP.m)[1],nf(rio[0],2),nf(rio[1],2),nf(tok[0],2),nf(tok[1],2)]])}
  </div>
  <div class="card">
    <h2>${t('أفريقيا مقابل بقية الميدان','Africa against the rest of the field')}</h2>
    <div id="cmp-afr"></div>
    ${expl('cmp_africa')}
  </div>
  <div class="card">
    <h2>${t('نتيجة الكتاب مقابل أطلس FIBA (رجال)','Book score against the FIBA atlas (men)')}</h2>
    <div class="chartbox" id="cmp-atlas"></div>
    <p class="small">${t(`مباريات الرجال المطابقة: ${SIBG.length}. المطابقة على النتيجة: ${SIBG.filter(x=>x.match).length}.`,`Men's games matched: ${SIBG.length}. Exact score matches: ${SIBG.filter(x=>x.match).length}.`)}</p>
    ${expl('cmp_atlas')}
  </div>`;
  document.getElementById('cmp-m').onchange=e=>{CMP.m=e.target.value;renderComparison()};
  groupBars(document.getElementById('cmp-chart'),{
    categories:[TRN['Rio 2016'][LANG],TRN['Tokyo 2020'][LANG]],
    series:[{name:t('رجال','men'),color:'#f0a03c',values:[rio[0],tok[0]]},{name:t('سيدات','women'),color:'#3fa9f5',values:[rio[1],tok[1]]}],
    w:640,h:280,fmt:v=>nf(v,CMP.m==='ppg'?1:2)});
  const afr=TEAMS.filter(x=>['SEN','NGR'].includes(x.code));
  const rest=TEAMS.filter(x=>!['SEN','NGR'].includes(x.code));
  const sum=(arr,k)=>arr.reduce((a,x)=>a+(x[k]||0),0);
  const gpA=sum(afr,'gp'),gpR=sum(rest,'gp');
  const afrEff=100*(sum(afr,'fgm')+0.5*sum(afr,'p3m'))/sum(afr,'fga'), restEff=100*(sum(rest,'fgm')+0.5*sum(rest,'p3m'))/sum(rest,'fga');
  document.getElementById('cmp-afr').innerHTML=tbl([t('المقياس','Measure'),t('أفريقيا','Africa'),t('بقية الميدان','Rest of field')],[
    [t('متوسط النقاط','Points a game'),nf(sum(afr,'pts_for')/gpA),nf(sum(rest,'pts_for')/gpR)],
    [t('متوسط المستقبل','Conceded a game'),nf(sum(afr,'pts_against')/gpA),nf(sum(rest,'pts_against')/gpR)],
    [t('eFG %','eFG %'),pc(afrEff),pc(restEff)],
    [t('متابعات/مباراة','Rebounds a game'),nf(sum(afr,'reb')/gpA),nf(sum(rest,'reb')/gpR)],
    [t('خسائر/مباراة','Turnovers a game'),nf(sum(afr,'tov')/gpA),nf(sum(rest,'tov')/gpR)],
    [t('نقاط البدلاء/مباراة','Bench points a game'),nf(sum(afr,'bench')/gpA),nf(sum(rest,'bench')/gpR)]]);
  scatter(document.getElementById('cmp-atlas'),{points:SIBG.map(p=>({x:p.sib[0],y:p.book[0],color:p.match?'#43c07a':'#e2574c',label:''})),w:640,h:300,xLabel:t('نقاط الأطلس','Atlas points'),yLabel:t('نقاط الكتاب','Book points')});
}
