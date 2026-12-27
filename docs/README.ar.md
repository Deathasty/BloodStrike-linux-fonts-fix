# إصلاح خطوط Blood Strike على Linux

[English](README.md) | [Русский](README.ru.md) | [Español](README.es.md) | **العربية** | [हिन्दी](README.hi.md) | [简体中文](README.zh-CN.md)

<div dir="rtl">

يصلح ظهور المربعات الفارغة (□) بدلًا من الأسماء المزخرفة (𝐀, 𝒜, 𝔸, …) في لعبة **Blood Strike** عند تشغيلها عبر Proton على لينكس.

## سبب المشكلة

تُخزَّن حروف مثل 𝐞 (U+1D41E) في UTF-16 على نصفين (`D835 DC1E`). تحت Wine تطلب اللعبة كل نصف على حدة، ولا يوجد في الخط رمز لأي منهما. انظر [ValveSoftware/Proton#10486](https://github.com/ValveSoftware/Proton/issues/10486).

تشترك كل الحروف الرياضية في النصف الأول `D835`، لذا يكفي النصف الثاني لمعرفة الحرف. يعدّل السكربت خطوط Proton:

- يربط `DC00`–`DFFF` بالحروف الرياضية؛
- يجعل الأنصاف الأولى (`D800`–`DBFF`) غير مرئية؛
- يضيف من خطوط Noto الرموز الناقصة التي تقل عن U+FFFF؛
- يعرض `•` بدل المربع لكل ما عدا ذلك.

لا تُعدَّل ملفات اللعبة ولا شيفرة Wine.

قبل: https://ibb.co/nsnw9VkR

بعد: https://ibb.co/TqbmQ1f7

## المتطلبات

- Python 3 و fontTools
- خطوط Noto

Arch Linux: `sudo pacman -S --needed python-fonttools noto-fonts`

## التثبيت

</div>

```sh
git clone https://github.com/Deathasty/bsfont-linux-fix ~/bsfont-linux-fix
chmod +x ~/bsfont-linux-fix/run.sh
```

<div dir="rtl">

Steam ← Blood Strike ← Properties ← Launch Options:

</div>

```
/home/USER/bsfont-linux-fix/run.sh %command%
```

<div dir="rtl">

ضع المتغيرات والأدوات التي تستخدمها حوله، مثلًا:

</div>

```
RADV_PERFTEST=gpl,nggc /home/USER/bsfont-linux-fix/run.sh gamescope -f -- gamemoderun %command%
```

<div dir="rtl">

تُعدَّل الخطوط عند تشغيل اللعبة، ثم مرة أخرى بعد تحديث Proton أو تغيير السكربت. تُكتب النتيجة في `log.txt`.

اختياري: انسخ `cambria.ttc` من نظام Windows الخاص بك بجانب `run.sh` لتظهر الحروف كما في Windows. لا ترفعه إلى المستودع، فهو خط مملوك.

## إصدارات Proton

- **Proton Experimental:** تم التأكد منه داخل اللعبة.
- **إصدارات أخرى في مجلدك الشخصي:** يُفترض أن تعمل، ولم تُختبر.
- **الإصدارات المثبتة في النظام (`/usr/share/steam`):** للقراءة فقط ويتم تخطيها. انسخ الإصدار إلى `~/.local/share/Steam/compatibilitytools.d/` وغيّر اسمه في `compatibilitytool.vdf`.

## القيود

- تظهر معظم الرموز التعبيرية كحرف عشوائي أو `•` لأن نصفها الثاني يتطابق مع الحروف الرياضية. مثلًا يبدو 🥀 مثل 𝕀 ويبدو 🗡 مثل 𝗡. لا يستطيع الخط التمييز بينها.
- تتغير الخطوط في **كل الألعاب** التي تستخدم إصدار Proton نفسه.
- تعديل الخطوط لا يمس اللعبة، لكن **لا ضمان** لكيفية تعامل نظام مكافحة الغش معه. استخدمه على مسؤوليتك.

## الإزالة

1. احذف `run.sh` من خيارات التشغيل.
2. استرجع الخطوط الأصلية (غيّر المسار لإصدار Proton آخر):

</div>

```sh
find "$HOME/.local/share/Steam/steamapps/common/Proton - Experimental/files/share" -name '*.ttf.orig' -exec sh -c 'mv "$1" "${1%.orig}"' _ {} \;
```

<div dir="rtl">

مع Proton الرسمي يمكنك أيضًا استخدام “Verify integrity of game files” على Proton نفسه في Steam.

</div>
