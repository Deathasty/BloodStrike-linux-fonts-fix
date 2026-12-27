# Linux 下 Blood Strike 字体修复

[English](README.md) | [Русский](README.ru.md) | [Español](README.es.md) | [العربية](README.ar.md) | [हिन्दी](README.hi.md) | **简体中文**

修复在 Linux 上用 Proton 运行 **Blood Strike** 时，花体昵称（𝐀、𝒜、𝔸 等）显示为方框（□，“豆腐块”）的问题。

## 原因

像 𝐞（U+1D41E）这样的字母在 UTF-16 中分成两半存储（`D835 DC1E`）。在 Wine 下，游戏会分别请求这两半，而字体里两者都没有对应的字形。参见 [ValveSoftware/Proton#10486](https://github.com/ValveSoftware/Proton/issues/10486).

所有数学字母的前半部分都是 `D835`，因此只看后半部分就能确定是哪个字母。脚本会修改 Proton 的字体：

- 将 `DC00`–`DFFF` 映射到数学字母；
- 让前半部分（`D800`–`DBFF`）不可见；
- 从 Noto 字体补充 U+FFFF 以下缺失的符号；
- 其他缺失字符显示为 `•`，而不是方框。

不修改游戏文件，也不修改 Wine 代码。

修复前：https://ibb.co/nsnw9VkR

修复后：https://ibb.co/TqbmQ1f7


## 依赖

- Python 3 和 fontTools
- Noto 字体

Arch Linux: `sudo pacman -S --needed python-fonttools noto-fonts`

## 安装

```sh
git clone https://github.com/Deathasty/bsfont-linux-fix ~/bsfont-linux-fix
chmod +x ~/bsfont-linux-fix/run.sh
```

Steam → Blood Strike → 属性 → 启动选项：

```
/home/USER/bsfont-linux-fix/run.sh %command%
```

已有的环境变量和包装程序写在它的前后，例如：

```
RADV_PERFTEST=gpl,nggc /home/USER/bsfont-linux-fix/run.sh gamescope -f -- gamemoderun %command%
```

游戏启动时自动修补字体；Proton 更新或脚本改动后会重新修补。结果写入 `log.txt`。

可选：把你自己 Windows 系统中的 `cambria.ttc` 放到 `run.sh` 旁边，数学字母就会和 Windows 上一样。请不要提交到仓库，它是专有字体。

## Proton 版本

- **Proton Experimental：**已在游戏中验证。
- **主目录中的其他 Proton 版本：**理论上可用，未验证。
- **系统目录中的版本（`/usr/share/steam`）：**只读，会被跳过。请复制到 `~/.local/share/Steam/compatibilitytools.d/`，并在 `compatibilitytool.vdf` 中改一个名字。

## 局限

- 大多数表情符号会显示为随机字母或 `•`，因为它们的后半部分与数学字母重合。例如 🥀 看起来像 𝕀，🗡 像 𝗡。字体无法区分。
- 使用同一 Proton 版本的**所有游戏**的字体都会改变。
- 修改字体不会改动游戏，但**无法保证**反作弊系统如何对待它。风险自负。

## 卸载

1. 从启动选项中删除 `run.sh`。
2. 恢复原始字体（其他 Proton 版本请修改路径）：

```sh
find "$HOME/.local/share/Steam/steamapps/common/Proton - Experimental/files/share" -name '*.ttf.orig' -exec sh -c 'mv "$1" "${1%.orig}"' _ {} \;
```

官方 Proton 也可以在 Steam 中对 Proton 本身执行“验证游戏文件的完整性”。
