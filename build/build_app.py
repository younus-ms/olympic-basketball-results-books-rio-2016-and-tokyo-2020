import json, re, io
A=json.load(open('data_agg.json')); AN=json.load(open('data_analyses.json'))
INV=A['inventory']
problems=[
 {'ta':'ربعان في مباراة واحدة لا يتفقان مع تقسيم 5 دقائق (ريو ٢٠١٦ سيدات، بيلاروسيا–تركيا)',
  'te':'Two quarters disagree with the 5-minute splits (Rio 2016 women, Belarus–Turkey)',
  'da':'تقسيم 5 دقائق يعطي 19-15-20-17، والأرباع المطبوعة 19-14-21-17. المجموع واحد (71) والفارق في توزيع نقطتين بين الربعين الثاني والثالث. لم يُصحح أي رقم؛ الرقمان معروضان، والأرباع المطبوعة هي المستخدمة في التحليلات.',
  'de':'The five-minute splits give 19-15-20-17 while the printed quarters are 19-14-21-17. The total is identical (71); two points are shifted between Q2 and Q3. Nothing was corrected: both are shown, and the printed quarters are what the analyses use.'},
 {'ta':'نفس التعارض في طوكيو ٢٠٢٠ رجال (إيطاليا–نيجيريا)',
  'te':'The same conflict at Tokyo 2020 men (Italy–Nigeria)',
  'da':'التقسيم يعطي 25-7 في الربعين الثالث والرابع، والمطبوع 24-8. المجموع 71 في الحالتين.',
  'de':'The splits give 25-7 in Q3–Q4 against a printed 24-8. Both total 71.'},
 {'ta':'خسائر فريق إسبانيا في مباراة واحدة لا تجمع إلى الرقم المطبوع (ريو ٢٠١٦ رجال)',
  'te':'Spain\'s team turnovers do not add up in one game (Rio 2016 men)',
  'da':'صف المجاميع يطبع 17 خسارة، ومجموع اللاعبين 16 وصف «الفريق/المدرب» صفر. فرق واحد غير مفسر. الرقم المطبوع هو المعروض، والفرق مذكور هنا.',
  'de':'The totals row prints 17 turnovers; the player rows sum to 16 and the Team / Coach row shows none. One unexplained turnover. The printed figure is shown and the gap is stated here.'},
 {'ta':'أربع مباريات في ريو بلا رقم حضور مطبوع',
  'te':'Four Rio games print no attendance figure',
  'da':'المباريات: RIO16-M-10 وRIO16-M-35 وRIO16-M-38 وRIO16-M-39. لا يُقدَّر الناقص ولا يُعوَّض بمتوسط، ومجموع الحضور المذكور في التطبيق هو مجموع المطبوع فقط.',
  'de':'Games RIO16-M-10, M-35, M-38 and M-39. The missing values are neither estimated nor filled with an average; the attendance total shown is the sum of printed figures only.'},
 {'ta':'حقول جدول مقارنة الفريقين تُترك فارغة في بعض المباريات',
  'te':'Fields in the two-team comparison table are left blank in some games',
  'da':f'«تغيّر التقدم» فارغ في {len(INV["blank_lead_changes"])} مباراة، «مرات التعادل» في {len(INV["blank_times_tied"])}، «أكبر تقدم» في {len(INV["blank_lead"])} حالة فريق، «نقاط البدلاء» في {len(INV["blank_bench"])}، «الهجوم السريع» في {len(INV["blank_fast"])}. الفارغ يبقى فارغًا ولا يدخل في أي متوسط.',
  'de':f'Lead changes are blank in {len(INV["blank_lead_changes"])} games, times tied in {len(INV["blank_times_tied"])}, biggest lead in {len(INV["blank_lead"])} team cases, bench points in {len(INV["blank_bench"])} and fast-break points in {len(INV["blank_fast"])}. Blank stays blank and enters no average.'},
 {'ta':'كتاب طوكيو ٢٠٢٠ لا يطبع أي رقم حضور',
  'te':'The Tokyo 2020 book prints no attendance at all',
  'da':'صفحة «ملخص الحضور» تحمل عناوين الجدول وثلاثة صفوف إجماليات فارغة، وسعة الصالة 21,000 فقط. لا صف واحد لأي مباراة. لذلك لا توجد أي مقارنة حضور بين النسختين.',
  'de':'The Attendance Summary page carries table headers, three empty total rows and the arena capacity of 21,000 — but not one row for any game. No attendance comparison between editions is therefore possible.'},
 {'ta':'كتاب طوكيو لا يحتوي قوائم لاعبين تفصيلية',
  'te':'The Tokyo book contains no detailed team rosters',
  'da':'لا صفحات «Team Roster»: لا تاريخ ميلاد ولا طول ولا نادٍ. لذلك لا تحليل للأعمار أو الأطوال في طوكيو؛ هذا التحليل موجود لريو فقط (24 قائمة).',
  'de':'There are no Team Roster pages: no dates of birth, heights or clubs. Age and height analyses therefore exist for Rio only (24 rosters).'},
 {'ta':'الترتيب النهائي في طوكيو يطبع الميدالية بدل رقم الترتيب للثلاثة الأوائل',
  'te':'Tokyo\'s final standings print the medal instead of a rank number for the top three',
  'da':'الصفوف الثلاثة الأولى تحمل Gold/Silver/Bronze بلا رقم. التطبيق يعرض 1/2/3 من اسم الميدالية، وهو استنتاج من تعريف الميدالية لا رقم مطبوع.',
  'de':'The first three rows carry Gold/Silver/Bronze with no number. The app shows 1/2/3 derived from the medal label, an inference from what a medal means, not a printed number.'},
 {'ta':'صفحات موسومة REVISED داخل الكتابين',
  'te':'Pages marked REVISED inside both books',
  'da':'الكتابان يحملان صفحات معدّلة (ريو ص120 وعدد من صفحات طوكيو). لا توجد صفحة مباراة مكررة: 76 رقم مباراة في ريو و52 في طوكيو، كل رقم مرة واحدة.',
  'de':'Both books contain revised pages (Rio p.120 and many Tokyo pages). No game page is duplicated: 76 game numbers in Rio and 52 in Tokyo, each appearing once.'},
 {'ta':'لا بُعد قطري للاعبين',
  'te':'No country dimension for players',
  'da':'الكتاب يطبع المنتخب لا جنسية اللاعب. أي تحليل «دولة» هنا هو تحليل منتخب، وليس تحليل مواليد أو أندية.',
  'de':'The book prints the team, not a player\'s nationality. Any "country" analysis here is a team analysis, not one of birthplaces or clubs.'},
]
verify={'ar':'','en':''}
try:
    v=json.load(open('verify_results.json'))
    verify={'ar':v['ar'],'en':v['en']}
except Exception:
    verify={'ar':'يُملأ بعد تشغيل سكربت التحقق المستقل.','en':'Filled after the independent verification script runs.'}
payload={'games':A['games'],'teams':A['teams'],'players':A['players'],'standings':A['standings'],'rosters':A['rosters'],
         'sibling_games':A['sibling_games'],'sibling_teams':A['sibling_teams'],'inventory':A['inventory'],
         'analyses':AN['analyses'],'sections':AN['sections'],'problems':problems,'verifyText':verify}
tpl=open('app/index.template.html').read()
css=open('app/style.css').read()
js='\n'.join(open(f'app/{f}').read() for f in ('charts.js','app1.js','app2.js','app3.js'))
html=tpl.replace('/*{{CSS}}*/',css).replace('/*{{DATA}}*/',json.dumps(payload,ensure_ascii=False,separators=(',',':'))).replace('/*{{JS}}*/',js)
open('index.html','w').write(html)
print('index.html bytes',len(html.encode()))
