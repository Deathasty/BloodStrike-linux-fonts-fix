# BloodStrike fonts fix on Linux

**English** | [Русский](README.ru.md) | [Español](README.es.md) | [العربية](README.ar.md) | [हिन्दी](README.hi.md) | [简体中文](README.zh-CN.md)

Fixes “tofu” boxes (□) instead of stylized nicknames (𝐀, 𝒜, 𝔸, …) in **Blood Strike** running through Proton on Linux.

## Why it happens

Letters such as 𝐞 (U+1D41E) are stored in UTF-16 as two units (`D835 DC1E`). Under Wine the game asks for each half separately, and the font has no glyph for either. See [ValveSoftware/Proton#10486](https://github.com/ValveSoftware/Proton/issues/10486).

All math letters share the first half, `D835`, so the second half identifies the letter. The script edits the Proton fonts:

- maps `DC00`–`DFFF` to the math letters;
- makes first halves (`D800`–`DBFF`) invisible;
- adds missing symbols below U+FFFF from Noto fonts;
- draws `•` instead of the tofu box for anything else.

Neither game files nor Wine code are modified.

Before: https://ibb.co/nsnw9VkR

After: https://ibb.co/TqbmQ1f7

## Requirements

- Python 3 and fontTools
- Noto fonts

On Arch Linux: `sudo pacman -S --needed python-fonttools noto-fonts`

## Install

```sh
git clone https://github.com/Deathasty/bsfont-linux-fix ~/bsfont-linux-fix
chmod +x ~/bsfont-linux-fix/run.sh
```

Steam → Blood Strike → Properties → Launch Options:

```
/home/USER/bsfont-linux-fix/run.sh %command%
```

Put any wrappers or variables you already use around it, for example:

```
RADV_PERFTEST=gpl,nggc /home/USER/bsfont-linux-fix/run.sh gamescope -f -- gamemoderun %command%
```

The fonts are patched on launch, and again after a Proton update or a change to the script. The result is written to `log.txt`.

Optional: copy `cambria.ttc` from your own Windows installation next to `run.sh` to get Windows-like math letters. Do not commit it, it is proprietary.

## Proton versions

- **Proton Experimental:** confirmed in game.
- **Other Proton builds in your home directory:** should work, not verified.
- **Builds installed system-wide (`/usr/share/steam`):** read-only and skipped. Copy the build into `~/.local/share/Steam/compatibilitytools.d/` and give it a different name in `compatibilitytool.vdf`.

## Limitations

- Most emoji show up as a random letter or `•`: their second halves collide with math letters. For example, 🥀 looks like 𝕀 and 🗡 looks like 𝗡. A font cannot tell them apart.
- The fonts change for **every game** that uses the same Proton build.
- Editing fonts does not touch the game, but there is **no guarantee** how its anti-cheat treats it. Use at your own risk.

## Uninstall

1. Remove `run.sh` from the launch options.
2. Restore the original fonts (change the path for another Proton build):

```sh
find "$HOME/.local/share/Steam/steamapps/common/Proton - Experimental/files/share" -name '*.ttf.orig' -exec sh -c 'mv "$1" "${1%.orig}"' _ {} \;
```

For official Proton you can instead use “Verify integrity of game files” on the Proton entry in Steam.
