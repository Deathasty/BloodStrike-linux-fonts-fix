# Linux पर Blood Strike फ़ॉन्ट फ़िक्स

[English](README.md) | [Русский](README.ru.md) | [Español](README.es.md) | [العربية](README.ar.md) | **हिन्दी** | [简体中文](README.zh-CN.md)

Linux पर Proton से चलाए गए **Blood Strike** में स्टाइल वाले निकनेम (𝐀, 𝒜, 𝔸, …) की जगह दिखने वाले खाली डिब्बे (□, “tofu”) ठीक करता है।

## ऐसा क्यों होता है

𝐞 (U+1D41E) जैसे अक्षर UTF-16 में दो हिस्सों (`D835 DC1E`) में रखे जाते हैं। Wine में गेम हर हिस्सा अलग से माँगता है और फ़ॉन्ट में किसी के लिए भी ग्लिफ़ नहीं होता। देखें [ValveSoftware/Proton#10486](https://github.com/ValveSoftware/Proton/issues/10486).

सभी गणितीय अक्षरों का पहला हिस्सा `D835` ही है, इसलिए दूसरे हिस्से से अक्षर पहचाना जा सकता है। स्क्रिप्ट Proton के फ़ॉन्ट बदलती है:

- `DC00`–`DFFF` को गणितीय अक्षरों से जोड़ती है;
- पहले हिस्सों (`D800`–`DBFF`) को अदृश्य करती है;
- U+FFFF से नीचे के गायब चिह्न Noto फ़ॉन्ट से जोड़ती है;
- बाकी सब के लिए डिब्बे की जगह `•` दिखाती है।

गेम की फ़ाइलें और Wine का कोड नहीं बदले जाते।

पहले: https://ibb.co/nsnw9VkR

बाद में: https://ibb.co/TqbmQ1f7


## ज़रूरतें

- Python 3 और fontTools
- Noto फ़ॉन्ट

Arch Linux: `sudo pacman -S --needed python-fonttools noto-fonts`

## इंस्टॉल करना

```sh
git clone https://github.com/Deathasty/bsfont-linux-fix ~/bsfont-linux-fix
chmod +x ~/bsfont-linux-fix/run.sh
```

Steam → Blood Strike → Properties → Launch Options:

```
/home/USER/bsfont-linux-fix/run.sh %command%
```

आप जो वेरिएबल या रैपर पहले से इस्तेमाल करते हैं, उन्हें इसके आगे-पीछे रखें, जैसे:

```
RADV_PERFTEST=gpl,nggc /home/USER/bsfont-linux-fix/run.sh gamescope -f -- gamemoderun %command%
```

गेम शुरू होने पर फ़ॉन्ट पैच होते हैं, और Proton अपडेट या स्क्रिप्ट बदलने के बाद दोबारा। नतीजा `log.txt` में लिखा जाता है।

वैकल्पिक: अपने Windows से `cambria.ttc` को `run.sh` के पास रखें, तो अक्षर Windows जैसे दिखेंगे। इसे रिपॉज़िटरी में न डालें, यह प्रोप्राइटरी फ़ॉन्ट है।

## Proton के संस्करण

- **Proton Experimental:** गेम में जाँचा गया।
- **होम डायरेक्टरी के दूसरे Proton:** चलने चाहिए, जाँचे नहीं गए।
- **सिस्टम में इंस्टॉल (`/usr/share/steam`):** सिर्फ़ पढ़ने लायक हैं, इसलिए छोड़ दिए जाते हैं। उसे `~/.local/share/Steam/compatibilitytools.d/` में कॉपी करें और `compatibilitytool.vdf` में अलग नाम दें।

## सीमाएँ

- ज़्यादातर इमोजी किसी भी अक्षर या `•` जैसे दिखते हैं, क्योंकि उनका दूसरा हिस्सा गणितीय अक्षरों से टकराता है। जैसे 🥀 𝕀 जैसा और 🗡 𝗡 जैसा दिखता है। फ़ॉन्ट इन्हें अलग नहीं कर सकता।
- उसी Proton को इस्तेमाल करने वाले **हर गेम** के फ़ॉन्ट बदल जाते हैं।
- फ़ॉन्ट बदलने से गेम नहीं बदलता, पर एंटी-चीट इसे कैसे लेगा, इसकी **कोई गारंटी नहीं**। अपने जोखिम पर इस्तेमाल करें।

## हटाना

1. Launch Options से `run.sh` हटाएँ।
2. मूल फ़ॉन्ट वापस लाएँ (दूसरे Proton के लिए पथ बदलें):

```sh
find "$HOME/.local/share/Steam/steamapps/common/Proton - Experimental/files/share" -name '*.ttf.orig' -exec sh -c 'mv "$1" "${1%.orig}"' _ {} \;
```

आधिकारिक Proton के लिए Steam में Proton पर “Verify integrity of game files” भी चला सकते हैं।
