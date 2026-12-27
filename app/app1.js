/* app1.js — language, helpers, explanations, overview and series screens. */
const P=JSON.parse(document.getElementById('payload').textContent);
const G=P.games, TEAMS=P.teams, PLAYERS=P.players, ST=P.standings, RO=P.rosters, SIBG=P.sibling_games, SIBT=P.sibling_teams, INV=P.inventory;
const ANALYSES=P.analyses, SECTIONS=P.sections;
const DRAWS=[{t:'Rio 2016',g:'M'},{t:'Rio 2016',g:'W'},{t:'Tokyo 2020',g:'M'},{t:'Tokyo 2020',g:'W'}];
let LANG=(function(){try{return localStorage.getItem('olybb.lang')||'ar'}catch(e){return 'ar'}})();
let SCREEN='overview';
const t=(ar,en)=>LANG==='ar'?ar:en;
const nf=(x,d=1)=>x==null?'—':Number(x).toLocaleString(LANG==='ar'?'en-US':'en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
const ni=(x)=>x==null?'—':Number(x).toLocaleString('en-US');
const pc=(x,d=1)=>x==null?'—':nf(x,d)+'%';
const TRN={'Rio 2016':{ar:'ريو ٢٠١٦',en:'Rio 2016'},'Tokyo 2020':{ar:'طوكيو ٢٠٢٠',en:'Tokyo 2020'}};
const GEN={M:{ar:'رجال',en:'men'},W:{ar:'سيدات',en:'women'}};
const ARN={AUS:'أستراليا',BLR:'بيلاروسيا',BRA:'البرازيل',CAN:'كندا',CHN:'الصين',ESP:'إسبانيا',FRA:'فرنسا',JPN:'اليابان',SEN:'السنغال',SRB:'صربيا',TUR:'تركيا',USA:'الولايات المتحدة',ARG:'الأرجنتين',CRO:'كرواتيا',LTU:'ليتوانيا',NGR:'نيجيريا',VEN:'فنزويلا',CZE:'التشيك',GER:'ألمانيا',IRI:'إيران',ITA:'إيطاليا',SLO:'سلوفينيا',BEL:'بلجيكا',KOR:'كوريا الجنوبية',PUR:'بورتوريكو'};
const ENN={};TEAMS.forEach(x=>ENN[x.code]=x.name);
const code=c=>LANG==='ar'?(ARN[c]||c):(ENN[c]||c);
const drawName=(d,short)=>{const tr=TRN[d.t][LANG],g=GEN[d.g][LANG];return short?tr:tr+' — '+g};
const U={ar:{title:'كرة السلة الأولمبية: كتب النتائج الرسمية',sub:'ريو ٢٠١٦ وطوكيو ٢٠٢٠ — 128 مباراة مقروءة من صفحة الكتاب المطبوعة، بلا إنترنت',def:'اجعل العربية اللغة الافتراضية',nav:{overview:'نظرة عامة',series:'السلاسل',comparison:'المقارنة',simulation:'المحاكاة',analyses:'التحليلات',sources:'المصادر والطريقة'},
 overview:{k1:'مباريات',k2:'بطولات (كتاب × جنس)',k3:'خطوط لاعبين مطبوعة',k4:'مشاركات أفريقية',k5:'مشاركات مصر',k6:'تحليلًا مرقّمًا'}},
 en:{title:'Olympic Basketball: the official results books',sub:'Rio 2016 and Tokyo 2020 — 128 games read from the printed page, offline',def:'Make English the default language',nav:{overview:'Overview',series:'Series',comparison:'Comparison',simulation:'Simulation',analyses:'Analyses',sources:'Sources & method'},
 overview:{k1:'games',k2:'tournaments (book × draw)',k3:'printed player lines',k4:'African entries',k5:'Egyptian entries',k6:'numbered analyses'}}};
/* explanations: what it measures / everyday analogy / where the numbers come from / why it matters */
const EXP={
 overview:{ar:{w:'ملخص الكتابين: عدد المباريات والنقاط والمشاركات، ومن يغيب.',a:'مثل غلاف التقرير: الأرقام الكبيرة قبل التفاصيل.',s:'كل رقم محسوب من صفحات المباريات في الكتابين، والمشاركات من قوائم المنتخبات المطبوعة.',y:'يعطيك الإطار قبل الدخول في أي تحليل: 128 مباراة، أربع بطولات، وصفر مصري.'},
           en:{w:'A summary of both books: games, points, entries, and who is absent.',a:'Like the cover page of a report: the big numbers before the detail.',s:'Every figure is computed from the game pages of the two books; entries come from the printed team lists.',y:'It sets the frame before any analysis: 128 games, four draws, zero Egypt.'}},
 chart_ppg:{ar:{w:'متوسط مجموع النقاط في المباراة لكل بطولة.',a:'مثل قياس سرعة الطريق: كم نقطة يمر في المباراة الواحدة.',s:'مجموع نقاط الفريقين في كل مباراة ÷ عدد المباريات، من صفحات الكتاب.',y:'يحدد إيقاع كل نسخة، وهو أساس كل مقارنة بين ريو وطوكيو.'},
            en:{w:'Average combined points per game in each draw.',a:'Like measuring traffic speed: how many points pass per game.',s:'Both teams\' points summed over every game ÷ games, from the book pages.',y:'It fixes each edition\'s pace and anchors every Rio–Tokyo comparison.'}},
 table_draws:{ar:{w:'جدول مقارنة البطولات الأربع: مباريات، نقاط، فارق، مباريات متقاربة، وقت إضافي.',a:'مثل جدول ترتيب صغير للبطولات نفسها لا للفرق.',s:'كل صف محسوب من مباريات الكتاب المطبوعة.',y:'يكشف الفروق بين النسختين والجنسين في سطر واحد لكل بطولة.'},
              en:{w:'The four draws side by side: games, points, margin, close games, overtime.',a:'A small league table of the tournaments themselves, not the teams.',s:'Each row is computed from that book\'s printed games.',y:'It shows the differences between editions and draws in one line each.'}},
 table_medals:{ar:{w:'الميداليات والترتيب النهائي كما طبعه الكتاب.',a:'مثل منصة التتويج في آخر صفحة.',s:'من جدول «الترتيب النهائي» في صفحة ملخص البطولة.',y:'يربط كل تحليل لاحق بالمنتخبات التي وصلت فعليًا.'},
               en:{w:'Medals and final ranking exactly as the book prints them.',a:'The podium on the last page.',s:'From the Final Standings table on each tournament summary page.',y:'It ties every later analysis to the teams that actually got there.'}},
 series_ctrl:{ar:{w:'اختيار البطولة والمقياس المرسوم.',a:'مثل تغيير القناة على نفس الشاشة.',s:'الاختيار يحدد أي مباريات وأي عمود من الكتاب يُرسم.',y:'يجعلك ترى النمط بنفسك بدل أن تقرأ استنتاجًا جاهزًا.'},
              en:{w:'Choose the draw and the measure to plot.',a:'Like changing channel on the same screen.',s:'The choice decides which games and which printed column are drawn.',y:'It lets you see the pattern yourself instead of reading a finished conclusion.'}},
 chart_totals:{ar:{w:'مجموع نقاط كل مباراة بترتيب التاريخ.',a:'مثل رسم نبض لكل يوم من أيام البطولة.',s:'نقاط الفريقين مجموعًا في كل صفحة مباراة، والتاريخ مطبوع أعلى الصفحة.',y:'يُظهر أيام التسجيل المرتفع وأي مباريات كانت بطيئة.'},
               en:{w:'Each game\'s combined points in date order.',a:'A pulse chart for each day of the tournament.',s:'Both teams\' points from each game page, dated from the printed header.',y:'It shows the high-scoring days and the slow games.'}},
 chart_quarters:{ar:{w:'مجموع نقاط كل ربع على كل المباريات.',a:'مثل تقسيم مباراة واحدة طويلة إلى أربع نشرات.',s:'أعمدة Q1–Q4 المطبوعة في كل صفحة مباراة، مجموعة على البطولة.',y:'يري أي ربع يحسم النقاط: البداية أم النهاية.'},
                 en:{w:'Points scored in each quarter, summed over the tournament.',a:'Like splitting one long game into four bulletins.',s:'The Q1–Q4 columns printed on every game page, summed.',y:'It shows which quarter carries the scoring: the start or the finish.'}},
 chart_margin:{ar:{w:'توزيع فوارق النتائج إلى شرائح.',a:'مثل فرز المباريات إلى «متقاربة» و«محسومة».',s:'الفارق = |نقاط أ − نقاط ب| لكل مباراة، ثم يُفرز إلى شرائح.',y:'يخبرك كم من البطولة كان تنافسيًا فعلًا.'},
               en:{w:'The spread of final margins by bucket.',a:'Sorting games into "close" and "decided".',s:'Margin = |A − B| per game, then bucketed.',y:'It tells you how much of the tournament was actually competitive.'}},
 chart_att:{ar:{w:'الحضور المطبوع لكل مباراة في ريو.',a:'مثل عدّاد الجمهور على البوابة.',s:'رقم «Attendance» المطبوع على صفحة كل مباراة في ريو فقط؛ طوكيو لا تطبع أرقام حضور.',y:'يربط الأداء بالجمهور، ويُظهر أن طوكيو أُقيمت بلا جمهور.'},
             en:{w:'Printed attendance per Rio game.',a:'The turnstile counter.',s:'The Attendance figure printed on each Rio game page only; Tokyo prints none.',y:'It ties performance to crowd, and shows Tokyo was played without one.'}},
 cmp_ctrl:{ar:{w:'اختيار المقياس الذي يُقارن بين النسختين والجنسين.',a:'مثل ميزان واحد تقيس به عدة أشياء.',s:'كل مقياس محسوب من مجاميع المنتخبات في الكتابين.',y:'يجعل المقارنة قابلة للتكرار بدل أن تكون رأيًا.'},
            en:{w:'Choose the measure compared across editions and draws.',a:'One scale used to weigh several things.',s:'Each measure is computed from team totals in the two books.',y:'It makes the comparison repeatable instead of an opinion.'}},
 cmp_bars:{ar:{w:'أعمدة مجمّعة تقارن ريو بطوكيو في الرجال والسيدات.',a:'مثل أربع كفّتين على ميزان واحد.',s:'المتوسطات من مجاميع المنتخبات ÷ مبارياتها.',y:'يُظهر هل الفرق بين النسختين أم بين الجنسين.'},
           en:{w:'Grouped bars comparing Rio and Tokyo, men and women.',a:'Four pans on one scale.',s:'Averages from team totals ÷ games.',y:'It shows whether the difference is the edition or the draw.'}},
 cmp_africa:{ar:{w:'أفريقيا مقابل بقية الميدان في التسديد والمتابعة والخسائر.',a:'مثل مقارنة فريق الحي بفريق المدينة في كل مهارة.',s:'من مجاميع منتخبات السنغال ونيجيريا مقابل كل المنتخبات.',y:'يحدد أي مهارة تصنع الفارق الأفريقي فعلًا.'},
              en:{w:'Africa against the rest of the field in shooting, rebounding and turnovers.',a:'Comparing the neighbourhood team with the city team skill by skill.',s:'From Senegal and Nigeria totals against every team.',y:'It identifies which skill actually creates the African gap.'}},
 cmp_atlas:{ar:{w:'نتيجة الكتاب مقابل نتيجة أطلس FIBA لكل مباراة رجال.',a:'مثل مقارنة وصلتين لنفس السباق.',s:'نقاط الكتاب من صفحة المباراة، ونقاط الأطلس من بيانات FIBA.',y:'أي نقطة بعيدة عن الخط القطري هي خلاف بين مصدرين لا خطأ في الرسم.'},
             en:{w:'Book score against FIBA-atlas score for every men\'s game.',a:'Two receipts for the same race.',s:'Book points from the game page; atlas points from FIBA data.',y:'Any point off the diagonal is a source disagreement, not a chart error.'}},
 sim1:{ar:{w:'تحويل إيقاع فريق إلى نقاط متوقعة لـ40 دقيقة.',a:'مثل تحويل سرعة سيارة إلى مسافة في ساعة.',s:'من متوسط نقاط الفريق في الأرباع المطبوعة.',y:'يعطيك توقعًا رقميًا يمكن اختباره مقابل النتيجة الفعلية.'},
        en:{w:'Turning a team\'s quarter pace into a 40-minute projection.',a:'Converting a car\'s speed into distance in an hour.',s:'From the team\'s average quarter scoring in the printed data.',y:'It gives a numeric projection you can test against the real score.'}},
 sim2:{ar:{w:'تحويل كفاءة التسديد والحيازات إلى نقاط.',a:'مثل حساب محصول حقل من البذور والمساحة.',s:'eFG والحيازات المقدّرة من مجاميع الفريق.',y:'يفصل أثر الكفاءة عن أثر عدد المحاولات.'},
        en:{w:'Turning shooting efficiency and possessions into points.',a:'Estimating a harvest from seed and area.',s:'eFG and estimated possessions from team totals.',y:'It separates the effect of efficiency from the effect of volume.'}},
 sim3:{ar:{w:'احتمال الفوز من فارق النتيجة في نهاية الربع الثالث.',a:'مثل نسبة نجاح سباق متبقٍ فيه لفّة واحدة.',s:'معدّل فوز الفرق المتقدمة بعد الثالث في 128 مباراة.',y:'يعطي قرارًا (كم نقطة تحتاج) بدل إحساس.'},
        en:{w:'Win probability from the lead after three quarters.',a:'Odds of winning a race with one lap left.',s:'The win rate of teams leading after Q3 across 128 games.',y:'It turns a feeling into a decision: how many points you need.'}},
 an_screen:{ar:{w:'147 تحليلًا مرقّمًا، كل واحد برقمه وصيغته وافتراضه واستنتاجه.',a:'مثل كتاب وصفات: المكونات ثم الخطوات ثم الطبق.',s:'كل رقم محسوب من صفحات الكتابين، والصيغة تعرض الأرقام نفسها.',y:'يمكنك التحقق من أي تحليل يدويًا بآلة حاسبة.'},
             en:{w:'147 numbered analyses, each with its figure, formula, assumption and conclusion.',a:'A cookbook: ingredients, steps, then the dish.',s:'Every number is computed from the two books, and the formula shows those numbers.',y:'You can check any analysis by hand with a calculator.'}},
 an_ctrl:{ar:{w:'تصفية التحليلات بالقسم أو بالبحث النصي.',a:'مثل فهرس كتاب.',s:'التصفية على عناوين التحليلات ومحتواها في اللغة الحالية.',y:'تصل إلى ما يهمك دون قراءة 147 بطاقة.'},
           en:{w:'Filter analyses by section or free text.',a:'A book index.',s:'Filtering over analysis titles and text in the current language.',y:'It gets you to what matters without reading 147 cards.'}},
 src_table:{ar:{w:'المصدران بالرابط الدقيق والحقوق كما نُشرت.',a:'مثل صفحة المراجع في بحث.',s:'من صفحة المكتبة الرقمية لمؤسسة LA84 لكل كتاب.',y:'تعرف من أين جاء كل رقم وبأي شروط يُستخدم.'},
             en:{w:'Both sources with exact URLs and the rights as published.',a:'A bibliography page.',s:'From the LA84 Foundation digital library page for each book.',y:'You know where every number came from and on what terms it may be used.'}},
 prob_table:{ar:{w:'مشاكل البيانات التي وُجدت في المصدر وكيف عُوملت.',a:'مثل قائمة ملاحظات المهندس قبل التسليم.',s:'من فحص آلي لكل صفحة مباراة، ومن مقارنة مع أطلس FIBA.',y:'لأن الرقم الخاطئ بلا تحذير أسوأ من رقم ناقص.'},
                en:{w:'Data problems found in the source and how each was handled.',a:'An engineer\'s punch list before handover.',s:'From an automated check of every game page and a comparison with the FIBA atlas.',y:'Because a wrong number with no warning is worse than a missing one.'}},
 verify_box:{ar:{w:'ما تحقق منه السكربتات المستقلة قبل التسليم.',a:'مثل توقيع الشاهد على النسخة.',s:'سكربت تحقق لا يشارك التطبيق في أي كود، يعيد حساب أرقام من الملفات الخام ويقارنها بما تعرضه الصفحة.',y:'يجعلك تثق بالرقم لأنك تعرف كيف تُحقّق منه.'},
                en:{w:'What independent scripts checked before delivery.',a:'A witness signing the copy.',s:'A verification script sharing no code with the app recomputes figures from the raw files and compares them with the rendered page.',y:'It earns trust in the numbers because you can see how they were checked.'}}
};
function expl(key){
  const e=EXP[key];if(!e)return '';
  const x=e[LANG];
  return `<details class="expl"><summary>${t('شرح مبسّط','Plain explanation')}</summary><dl>
  <dt>${t('ماذا يقيس','What it measures')}</dt><dd>${x.w}</dd>
  <dt>${t('تشبيه من الحياة','Everyday analogy')}</dt><dd>${x.a}</dd>
  <dt>${t('من أين تأتي الأرقام','Where the numbers come from')}</dt><dd>${x.s}</dd>
  <dt>${t('لماذا يهم','Why it matters')}</dt><dd>${x.y}</dd></dl></details>`;
}
/* ---------- aggregates ---------- */
function gamesOf(dr){return G.filter(g=>g.tournament===dr.t&&g.gender===dr.g)}
function teamsOf(dr){return TEAMS.filter(x=>x.tournament===dr.t&&x.gender===dr.g)}
function aggOf(dr){
  const gs=gamesOf(dr),ts=teamsOf(dr);
  const pts=gs.map(g=>g.total),mg=gs.map(g=>g.margin);
  const s=(k)=>ts.reduce((a,x)=>a+(x[k]||0),0);
  const teamGames=ts.reduce((a,x)=>a+x.gp,0);
  const d={games:gs.length,teams:ts.length,points:pts.reduce((a,b)=>a+b,0),margin:mg.reduce((a,b)=>a+b,0)/gs.length,
    close:mg.filter(m=>m<=5).length,blow:mg.filter(m=>m>=20).length,ot:gs.filter(g=>g.ot).length,
    fga:s('fga'),fgm:s('fgm'),p3a:s('p3a'),p3m:s('p3m'),fta:s('fta'),ftm:s('ftm'),oreb:s('oreb'),reb:s('reb'),
    ast:s('ast'),tov:s('tov'),stl:s('stl'),blk:s('blk'),bench:s('bench'),paint:s('paint'),fast:s('fast'),teamGames};
  d.ppg=d.points/gs.length;
  d.efg=100*(d.fgm+0.5*d.p3m)/d.fga; d.ts=100*d.points/(2*(d.fga+0.44*d.fta));
  d.tpar=100*d.p3a/d.fga; d.ftr=100*d.fta/d.fga;
  d.poss=(d.fga+0.44*d.fta-d.oreb+d.tov)/teamGames;
  d.benchShare=100*d.bench/d.points; d.paintShare=100*d.paint/d.points;
  return d;
}
function finalRow(dr,code){const it=ST.find(x=>(x.book==='rio2016'?'Rio 2016':'Tokyo 2020')===dr.t&&x.gender===dr.g);if(!it)return null;return it.final.find(r=>r.team===code)}
function rankOf(dr,code){const r=finalRow(dr,code);if(!r)return null;return r.rank||({Gold:1,Silver:2,Bronze:3})[r.medal]||null}
function teamRow(dr,code){return TEAMS.find(x=>x.tournament===dr.t&&x.gender===dr.g&&x.code===code)}
