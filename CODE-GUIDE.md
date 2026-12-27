# دليل الكود — Code guide

## البنية — Layout

```
raw/rio2016.pdf, raw/tokyo2020.pdf   الملفان الخام كما نُزّلا (fetch.py)
build/parse_games.py                 قارئ صفحات المباريات (كلمات + إحداثيات)
build/parse_tables.py                قوائم المنتخبات، جداول المجموعات، الترتيب النهائي
build/make_data.py                   يبني data_games.json و data_rosters.json و data_standings.json
build/validate.py                    فحص آلي لكل مباراة (الأرباع، المجاميع، نقاط اللاعبين)
build/derive.py                      تجميعات المنتخبات واللاعبين + مطابقة أطلس FIBA -> data_agg.json
build/analyses.py                    يولّد 147 تحليلًا ثنائي اللغة -> data_analyses.json
build/build_app.py                   يدمج CSS + JS + JSON في index.html واحد
app/index.template.html              الهيكل
app/style.css                        الأنماط (RTL/LTR)
app/charts.js                        رسوم SVG: أعمدة، أعمدة مجمّعة، خط، انتشار، خريطة حرارية
app/app1.js                          اللغة، الترجمة، الشروح، نظرة عامة، السلاسل
app/app2.js                          المقارنة، المحاكاة، التحليلات، المصادر
app/app3.js                          التشغيل، التنقل، hash (#screen&lang=xx&d=N)
verify/verify_independent.py         تحقق مستقل (pdftotext) ومقارنة بما تعرضه الصفحة
verify/selftest.mjs                  اختبار نقرات + لقطات عبر CDP
```

## إعادة البناء — Rebuild

```bash
python3 fetch.py                  # ينزّل الكتابين ويتحقق من البصمة
python3 build/make_data.py        # PDF -> JSON
python3 build/validate.py         # فحص الاتساق
python3 build/derive.py           # تجميعات + مطابقة الأطلس
python3 build/analyses.py         # التحليلات
python3 build/build_app.py        # index.html
python3 verify/verify_independent.py
node verify/selftest.mjs
```

## كيف يُقرأ الجدول — How a table row is read

كل صفحة مباراة تُقرأ ككلمات بإحداثياتها. سطرا العنوان يعطيان مراكز الأعمدة (MIN، M/A، %، …، PTS). كل رقم يُسند إلى العمود الأقرب لمركزه، لا إلى ترتيبه في السطر، لأن الخلايا الفارغة تُسقط أرقامًا من الترتيب. صفوف اللاعبين تُعرف ببدئها برقم قميص (وقد يسبقه `*` للاعب الأساسي)، وصف `Totals` يعطي مجاميع الفريق، وصف `Team / Coach` يعطي متابعات وخسائر وأخطاء الفريق غير المنسوبة للاعبين.

## من أين يأتي كل رقم في الشاشات — Where each screen's numbers come from

- **نظرة عامة**: مباريات ومجاميع من `games`؛ الميداليات من `standings.final` (المطبوع)؛ أفريقيا من `teams` حيث الرمز SEN أو NGR.
- **السلاسل**: `games` للبطولة المختارة؛ نقاط الأرباع من `teams[].quarters`؛ الفوارق من `total`/`margin`؛ الحضور من `attendance` (ريو فقط).
- **المقارنة**: تجميعات `teams` (fgm/fga/p3m/p3a/fta/oreb/tov/reb…) لكل بطولة؛ أفريقيا مقابل البقية بنفس الحقول؛ الكتاب مقابل الأطلس من `sibling_games`.
- **المحاكاة**: كلها من `teams` (نقاط، مباريات، محاولات، متابعات هجومية، خسائر) ومن `games` (فارق الربع الثالث).
- **التحليلات**: نصوص مولّدة في `build/analyses.py` بأرقام محسوبة وقت التوليد، ومضمّنة كما هي.

## قواعد ثابتة في الكود — Hard rules in the code

1. لا تُعبأ قيمة فارغة ولا تُصحح قيمة متعارضة. الحقل الفارغ يبقى فارغًا ويُذكر عدّه.
2. `assign()` يرفض أي رقم يبعد أكثر من 14 نقطة عن مركز عموده ويضعه في `_unassigned` بدل تخمينه.
3. DNP ليست صفرًا: تُستبعد من متوسطات اللاعبين.
4. المجاميع المطبوعة تشمل صف «الفريق/المدرب»؛ مجاميع اللاعبين لا تشمله. كل مقارنة بينهما تمر عبر `validate.py` الذي يضيف الصف قبل الحكم.
5. `verify_independent.py` لا يستورد أي شيء من `build/` ولا من `app/`: مسار استخراج مختلف تمامًا (pdftotext) حتى يكون التحقق مستقلًا فعلًا.
