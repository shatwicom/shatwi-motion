<div dir="rtl">

# shatwi-motion 🎬

**سكل مجاني لـClaude Code يسوي لك فيديوهات موشن عمودية بالعربي** (تيك توك، ريلز، شورتس) من فكرة أو نص. بدون تصوير، وبدون صوت، وبدون مونتاج.

<p align="center"><img src="docs/img/cover.jpg" width="300" alt="غلاف فيديو تجريبي"></p>

▶️ **شوف فيديو تجريبي:** [docs/demo.mp4](docs/demo.mp4) (هذا الفيديو نفسه مسوّى بالسكل)

<p align="center"><img src="docs/img/scenes.jpg" alt="مشاهد من الفيديو التجريبي"></p>

## وش يسوي؟

- **أسلوب «الخطوات»:** انتقالات ناعمة بدون قطع، وثيم فاتح وغامق يتبدّلون، ورقم خطوة كبير ورا كل خطوة.
- **كابشن عربي كاريوكي:** الكلمة تنوّر بوقتها، والكلمة المهمة بلون بارز.
- **13 نوع مشهد متحرك:** متصفح والماوس يضغط، تيرمنال ينكتب، مجلد تطيح فيه بطاقات، عدّاد، رسالة تنرسل، كلمة ضخمة، طريق يترسم، وغيرها.
- **أي لون تبيه بسطر واحد**، والحركة نفسها.
- **موسيقى خلفية مولّدة بالكود** ما عليها أي حقوق، ومؤثرات صوتية خفيفة.
- **فحص جودة قبل التسليم:** المقاس، والعلو المناسب للمنصات، والشاشة السودا، ومناطق أزرار التطبيقات.

## التثبيت بـ3 خطوات

### 1) حمّل Claude Code
<img src="docs/img/step1.jpg" width="220" align="left" alt="الخطوة 1">

من [claude.com/download](https://claude.com/download). يحتاج اشتراك Claude (Pro أو أعلى).

<br clear="left">

### 2) الصق له هذا الأمر
<img src="docs/img/step2.jpg" width="220" align="left" alt="الخطوة 2">

افتح Claude Code والصق:

```
Install the skill from https://github.com/shatwicom/shatwi-motion into ~/.claude/skills/shatwi-motion, then run its setup check and install anything missing.
```

<br clear="left">

### 3) يتأكد من أدواتك
<img src="docs/img/step2b.jpg" width="220" align="left" alt="فحص الأدوات">

يفحص FFmpeg وNode.js وPython وHyperFrames، ويعطيك أمر تثبيت اللي ناقص (ويستأذنك قبل ما يثبّت).

<br clear="left">

### 4) اطلب فيديو
<img src="docs/img/step3.jpg" width="220" align="left" alt="الخطوة 3">

قل له مثلاً:
> سو لي فيديو موشن عن 5 نصائح للنوم

يسألك عن اللون والختام، ويعرض عليك السكربت، وبعد موافقتك يطلع لك الفيديو والغلاف.

<br clear="left">

## تثبيت يدوي (لو تبي)

**ويندوز (PowerShell):**
```powershell
git clone https://github.com/shatwicom/shatwi-motion "$HOME\.claude\skills\shatwi-motion"
py "$HOME\.claude\skills\shatwi-motion\scripts\setup_check.py" --fix
```

**ماك:**
```bash
git clone https://github.com/shatwicom/shatwi-motion ~/.claude/skills/shatwi-motion
python3 ~/.claude/skills/shatwi-motion/scripts/setup_check.py --fix
```

## الأوامر (لو تبي تشغّله بنفسك)
| الأمر | وش يسوي |
|---|---|
| `sm.py new <اسم> [--example]` | مشروع جديد (مع مثال جاهز) |
| `sm.py check <اسم>` | يبني ويفحص قبل الرندر |
| `sm.py render <اسم>` | الفيديو كامل: رندر + موسيقى + مؤثرات + فحص جودة |
| `sm.py fonts <اسم>` | لقطة بالخطين (Alexandria وCairo) عشان تختار |

الفيديو كله يتكتب في ملف واحد `hf/spec.json`. الشرح في [rules/spec.md](rules/spec.md).

## مشاكل شائعة
- **«مو موجود» بعد التثبيت بـwinget:** سكّر الترمنال وافتح واحد جديد.
- **أول رندر بطيء:** ينزّل متصفح للتصوير أول مرة بس.
- **الحروف العربية مفصولة:** لا تستخدم `letter-spacing` ولا تقسّم الكلمة لحروف ([rules/arabic.md](rules/arabic.md)).

## المصادر والرخص
- الكود: [MIT](LICENSE) © محمد الشتوي.
- الخطوط: Alexandria وCairo بـ[رخصة OFL](template/assets/fonts/).
- المؤثرات الصوتية: CC0 (Kenney وSaoud SFX Pack). التفاصيل في [CREDITS.md](CREDITS.md).
- المحرّك: [HyperFrames](https://github.com/heygen-com/hyperframes) و[GSAP](https://gsap.com).

---
سوّاه [@shatwicom](https://www.tiktok.com/@shatwicom). لو سويت فيديو بالسكل، منشنّي أشوفه 🤍

</div>
