# كرة السلة الأولمبية — كتب النتائج الرسمية: ريو ٢٠١٦ وطوكيو ٢٠٢٠

**أسئلة يجيبها:** أي المنتخبات تحسّنت بين الدورتين؟ وهل يطابق الكتاب أطلس FIBA؟
**Questions it answers:** Which teams improved between the two Games, and do the books agree with the FIBA atlas?

> **البيانات غير مضمّنة في هذا المستودع** — ترخيص المصدر لا يسمح بإعادة توزيع البيانات. الكود وسكربتات البناء والتحليلات موجودة كاملة، وطريقة تنزيل البيانات من المصدر مشروحة في قسم تحديث البيانات أدناه.
> **The data is not included in this repository** — the source licence does not permit redistribution. The code, build scripts and analyses are complete; how to fetch the data yourself is described in the data-refresh section below.


![لقطة من البرنامج / Screenshot](shots/overview-en.png)


تطبيق تحليل واحد يعمل بلا إنترنت، مبني على كتابَي النتائج الرسميين اللذين نشرتهما مؤسسة LA84: كل مباراة وكل ربع وكل خط لاعب مطبوع في الكتابين، مقروءًا من الصفحة لا من بيانات وسيطة. 128 مباراة، 3,072 خط لاعب، 48 مشاركة منتخب، 147 تحليلًا مرقّمًا، ثلاث محاكاات.

**مصر وأفريقيا أولًا.** لا مباراة مصرية في الكتابين: مصر لم تتأهل لكرة السلة في الدورتين، وليس في أي صفحة رقم عنها. العالم العربي كله صفر من 48 مشاركة. أفريقيا ممثلة بأربع مشاركات: السنغال (سيدات ٢٠١٦)، نيجيريا (رجال ٢٠١٦)، نيجيريا (رجال وسيدات ٢٠٢٠)، بمجموع فوز واحد في 16 مباراة. التحليل يبدأ من هنا ثم يتسع.

**ما داخل المجلد**

- `index.html` — التطبيق كاملًا في ملف واحد: البيانات والتحليلات مضمّنة، الرسوم SVG مكتوبة يدويًا، ولا طلب شبكة واحد عند التشغيل. عربي وإنجليزي مع لغة افتراضية محفوظة ودعم كامل للاتجاه من اليمين.
- `screenshots/` — صور حقيقية من Chrome لكل شاشة في اللغتين (12 صورة).
- `source.zip` — الملفان الخام (PDF)، سكربتات البناء والاستخراج، بيانات التحليل (JSON)، سكربتات التحقق، و`fetch.py` بالروابط الدقيقة.
- `README.md` (هذا الملف)، `LOG.md`، `CODE-GUIDE.md`.

**الشاشات**: نظرة عامة، السلاسل الزمنية (مع جدول كل مباريات البطولة)، المقارنة (ريو مقابل طوكيو، أفريقيا مقابل الميدان، الكتاب مقابل أطلس FIBA)، المحاكاة، 147 تحليلًا مرقّمًا في عشرة أقسام، المصادر والطريقة. كل شاشة وكل رسم وكل جدول وكل عنصر تحكم يحمل شرحًا مبسطًا مطويًا: ماذا يقيس، تشبيه من الحياة، من أين تأتي الأرقام، ولماذا يهم.

**المحاكاة**: ثلاث. (١) توقع نتيجة مواجهة بين فريقين من متوسط هجوم أحدهما وما يستقبله الآخر، مع مقارنة بالنتيجة الفعلية إن لعبا وخطأ التوقع. (٢) أثر تغيّر كفاءة التسديد على النقاط، مع الحساب العكسي لكفاءة eFG المطلوبة لهدف نقاط. (٣) احتمال الفوز من فارق الربع الثالث، مقيسًا من 128 مباراة، مع أصغر فارق يبلغ 90%. كل ناتج موسوم «مقيس» أو «متوقع».

**مشاكل البيانات التي وُجدت في المصدر** (كلها معروضة داخل التطبيق، ولا شيء منها صُحح بصمت): تعارض في مباراتين بين تقسيم 5 دقائق والأرباع المطبوعة (فارق نقطتين، والمجموع واحد)؛ خسائر إسبانيا في مباراة تطبع 17 ومجموع لاعبيها 16؛ أربع مباريات ريو بلا رقم حضور؛ كتاب طوكيو لا يطبع أي حضور إطلاقًا (جدول فارغ) ولا قوائم لاعبين؛ ترتيب طوكيو النهائي يطبع الميدالية بدل رقم للثلاثة الأوائل؛ لا بُعد قطري للاعبين، فكل تحليل «دولة» هو تحليل منتخب.

**التحقق**: سكربت مستقل لا يشارك التطبيق في أي كود يقرأ الـPDF بمسار مختلف (pdftotext)، يعيد حساب 43 رقمًا، ويجدها كلها فيما تطبعه الصفحة فعلًا في Chrome بلا واجهة (43/43). اختبار نقرات لكل شاشة وقسم وتحكم وتحليل في اللغتين: 0 خطأ JavaScript، 0 طلب شبكة. ومقارنة خارجية: 64/64 مباراة رجال مطابقة لأطلس FIBA على النتيجة.

**الحقوق**: لا ينشر المصدر ترخيصًا مفتوحًا. الحقوق المطبوعة على صفحتَي الكتابين: «نُشر بإذن من اللجنة الأولمبية الدولية»، وهي ليست ترخيص إعادة استخدام. هذا التطبيق أداة تحليل شخصية تنسب كل رقم إلى الكتاب، ولا تعيد توزيع البيانات كمنتج مستقل. راجع الشروط بنفسك قبل أي استخدام خارج هذا السياق.

---

# Olympic Basketball — the official results books: Rio 2016 and Tokyo 2020

One offline analysis app built on the two official results books published by the LA84 Foundation: every game, every quarter and every printed player line, read from the page rather than from an intermediate dataset. 128 games, 3,072 player lines, 48 team entries, 147 numbered analyses, three simulations.

**Egypt and Africa first.** There is no Egyptian game in either book: Egypt did not qualify for basketball at either Games, and no page holds a figure about it. The whole Arab world is zero of 48 entries. Africa is represented by four entries — Senegal (women 2016), Nigeria (men 2016), Nigeria (men and women 2020) — with one win in 16 games. The analysis starts there and widens.

**What is in the folder**

- `index.html` — the whole app in one file: data and analyses embedded, charts hand-written as SVG, zero network calls at run time. Arabic and English with a saved default language and full right-to-left support.
- `screenshots/` — real Chrome captures of every screen in both languages (12 images).
- `source.zip` — the two raw PDFs, the build and extraction scripts, the analysis data (JSON), the verification scripts and `fetch.py` with the exact URLs.
- `README.md` (this file), `LOG.md`, `CODE-GUIDE.md`.

**Screens**: overview, series (with a table of every game in the draw), comparison (Rio vs Tokyo, Africa vs the field, book vs the FIBA atlas), simulation, 147 numbered analyses in ten sections, sources and method. Every screen, chart, table and control carries a collapsed plain explanation: what it measures, an everyday analogy, where the numbers come from, why it matters.

**Simulations**: three. (1) A head-to-head score projection from one team's offence and the other's defence, compared with the actual result when they met, with the projection error. (2) The effect of a change in shooting efficiency on points, with the reverse calculation for the eFG needed to reach a points target. (3) Win probability from the three-quarter lead, measured across 128 games, with the smallest lead that reaches 90%. Every output is tagged measured or projected.

**Data problems found in the source** (all stated inside the app; nothing corrected silently): two games where the five-minute splits disagree with the printed quarters by two points (same total); one Spain game printing 17 team turnovers against 16 from its players; four Rio games with no attendance figure; the Tokyo book prints no attendance at all (empty table) and no team rosters; Tokyo's final standings print the medal instead of a rank number for the top three; there is no country dimension for players, so every "country" analysis here is a team analysis.

**Verification**: an independent script sharing no code with the app reads the PDFs by a different path (pdftotext), recomputes 43 figures and finds every one of them in what the rendered page actually prints in headless Chrome (43/43). A click-through test of every screen, section, control and analysis in both languages: 0 JavaScript errors, 0 network requests. External comparison: 64/64 men's games match the FIBA atlas score exactly.

**Rights**: the source publishes no open licence. The rights line printed on both books is "Published with the permission of the International Olympic Committee", which is not a reuse licence. This app is a personal analysis tool that credits every figure to the book and does not redistribute the data as a standalone product. Check the terms yourself before any use outside this context.

## لينكس / Linux

```bash
bash run.sh
```

البيانات غير مضمّنة هنا، فالسكربت يتأكد من بايثون ويترجم سكربتات البناء ويطبع أمر البناء `python3 build/build_app.py` بعد تنزيل الكتابين من مصدرهما.

```bash
bash run.sh
```

The data is not included, so the script checks python3, compiles the build scripts and prints the build command `python3 build/build_app.py` to run after fetching the two books from the source.
