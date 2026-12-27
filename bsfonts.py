#!/usr/bin/env python3
"""
Adds math letters and symbols to Proton fonts
so Blood Strike nicknames have no tofu (□).

Usage:
    bsfonts.py arial.ttf tahoma.ttf [other.ttf ...]
"""

import os
import shutil
import sys
from copy import deepcopy
from pathlib import Path

from fontTools.ttLib import TTFont, TTCollection
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

# ---- settings ----

FALLBACK = "•"

HERE = Path(__file__).resolve().parent
NOTO = Path(os.environ.get("FONT_SRC", "/usr/share/fonts/noto"))
CAMBRIA = HERE / "cambria.ttc"

SYMBOL_FONTS = [
    "NotoSansSymbols",
    "NotoSansSymbols2",
    "NotoSansMath",
    "NotoSans",
    "NotoSansRunic",
    "NotoSansJavanese",
    "NotoSansCanadianAboriginal",
    "NotoSerifTibetan",
    "NotoSansThai",
    "NotoSansGeorgian",
    "NotoSansEthiopic",
    "NotoSansCherokee",
    "NotoSansOgham",
]


def math_source():
    if CAMBRIA.exists():
        for f in TTCollection(CAMBRIA).fonts:
            if 0x1D400 in (f.getBestCmap() or {}):
                return f
        print("warning: cambria.ttc found but no math block inside, falling back")

    path = Path(os.environ.get("MATH_FONT", NOTO / "NotoSansMath-Regular.ttf"))
    if not path.exists():
        print(f"error: math font not found: {path}")
        sys.exit(1)
    return TTFont(path)


def load_symbol_fonts():
    fonts = []
    for name in SYMBOL_FONTS:
        p = NOTO / f"{name}-Regular.ttf"
        if p.exists():
            try:
                fonts.append(TTFont(p))
            except Exception as e:
                print(f"warning: could not open {p}: {e}")
    return fonts


def patch(path: Path, math: TTFont, symbols: list):
    path = Path(path)
    backup = Path(str(path) + ".orig")

    font = TTFont(path)

    if 0xD835 not in (font.getBestCmap() or {}):     # clean file (first run or Proton update)
        shutil.copy2(path, backup)
    elif backup.exists():                            # already patched: rebuild from the original
        font = TTFont(backup)
    else:
        print(f"warning: {path.name} looks patched but no .orig found")

    if "glyf" not in font:
        print(f"skip {path.name}: no glyf table (CFF/OTF not supported)")
        return

    glyf = font["glyf"]
    hmtx = font["hmtx"]
    vmtx = font["vmtx"] if "vmtx" in font else None
    order = list(font.getGlyphOrder())
    cmaps = [t for t in font["cmap"].tables if t.isUnicode() and t.format in (4, 12)]
    have = dict(font.getBestCmap() or {})

    def add(name, glyph, width):
        if name not in order:
            order.append(name)
        glyf.glyphs[name] = glyph
        glyf.glyphOrder = order
        glyph.recalcBounds(glyf)
        hmtx[name] = (width, getattr(glyph, "xMin", 0))
        if vmtx is not None:
            vmtx[name] = (font["head"].unitsPerEm, 0)

    def copy_glyph(src, sset, gname, name):
        scale = font["head"].unitsPerEm / src["head"].unitsPerEm
        rec = DecomposingRecordingPen(sset)
        sset[gname].draw(rec)
        pen = TTGlyphPen(None)
        rec.replay(TransformPen(pen, (scale, 0, 0, scale, 0, 0)))
        width = round(sset[gname].width * scale)
        add(name, pen.glyph(), width)

    new = {}
    stats = {"math": 0, "symbols": 0}

    msmap = math.getBestCmap() or {}
    msset = math.getGlyphSet()
    for i in range(0x400):
        cp = 0x1D400 + i
        if cp in msmap:
            gname = f"math{cp:X}"
            copy_glyph(math, msset, msmap[cp], gname)
            new[cp] = new[0xDC00 + i] = gname
            stats["math"] += 1

    for src in symbols:
        sset = src.getGlyphSet()
        for cp, gname in (src.getBestCmap() or {}).items():
            if cp > 0xFFFF:
                continue
            if 0xD800 <= cp <= 0xF8FF:
                continue
            if cp in have or cp in new:
                continue
            copy_glyph(src, sset, gname, f"bmp{cp:X}")
            new[cp] = f"bmp{cp:X}"
            stats["symbols"] += 1

    add("mathhigh", TTGlyphPen(None).glyph(), 0)
    new.update({c: "mathhigh" for c in range(0xD800, 0xDC00)})

    for c in (0x200B, 0x200C, 0x200D, 0x2060, *range(0xFE00, 0xFE10)):
        if c not in have:
            new[c] = "mathhigh"

    font.setGlyphOrder(order)
    glyf.glyphOrder = order
    if "maxp" in font:
        font["maxp"].numGlyphs = len(order)

    known = {**have, **new}

    for t in cmaps:
        t.cmap.update({c: n for c, n in new.items() if t.format == 12 or c <= 0xFFFF})

    if not any(t.format == 12 for t in cmaps):
        from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
        t = CmapSubtable.newSubtable(12)
        t.platformID, t.platEncID, t.language = 3, 10, 0
        t.cmap = {**have, **new}
        font["cmap"].tables.append(t)

    if ord(FALLBACK) in known:
        name = known[ord(FALLBACK)]
        glyf[".notdef"] = deepcopy(glyf[name])
        hmtx[".notdef"] = hmtx[name]

    for tag in ("hdmx", "LTSH", "VDMX", "DSIG"):
        if tag in font:
            del font[tag]

    if len(order) > 0xFFFF:
        print(f"skip {path.name}: would exceed 65535 glyphs ({len(order)})")
        return

    tmp = path.with_suffix(".tmp")
    font.save(tmp)
    tmp.replace(path)

    print(
        f"{path.name} ok  "
        f"(math={stats['math']}, symbols={stats['symbols']}, "
        f"total codes={len(new)})"
    )


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: bsfonts.py font1.ttf [font2.ttf ...]")
        sys.exit(1)

    math = math_source()
    symbols = load_symbol_fonts()
    print(f"math source: {'cambria' if CAMBRIA.exists() else 'noto'}")
    print(f"symbol fonts loaded: {len(symbols)}")

    for arg in sys.argv[1:]:
        try:
            patch(Path(arg), math, symbols)
        except Exception as e:
            print(f"error patching {arg}: {e}")
            raise
