#!/usr/bin/env bash
# Patches fonts of whichever Proton Steam is launching, then starts the game.
S="$(cd "$(dirname "$0")" && pwd)"

# Steam passes ".../<Proton folder>/proton" among the arguments
PROTON=""
for a in "$@"; do
    case "$a" in */proton) PROTON="${a%/proton}" ;; esac
done

patch_fonts() {
    if [ -z "$PROTON" ]; then echo "Proton not found in: $*"; return; fi
    local share="$PROTON/files/share" f
    local fonts=()
    for f in "$share/fonts/"*.ttf "$share/wine/fonts/"*.ttf; do
        [ -f "$f" ] || continue
        case "$(basename "$f")" in
            marlett.ttf|webdings.ttf|wingding.ttf|symbol.ttf|lucon.ttf|msyh.ttf|msyhbd.ttf)
                continue ;;
        esac
        [ -w "$f" ] || { echo "read-only, not patched: $f"; continue; }
        fonts+=("$f")
    done
    [ ${#fonts[@]} -gt 0 ] || return

    local stamp="$S/stamp-$(printf %s "$PROTON" | cksum | cut -d' ' -f1)"
    local files=("${fonts[@]}" "$S/bsfonts.py")
    [ -f "$S/cambria.ttc" ] && files+=("$S/cambria.ttc")
    [ "$(sha256sum "${files[@]}" 2>/dev/null)" = "$(cat "$stamp" 2>/dev/null)" ] && return

    echo "patching: $PROTON"
    env -u LD_LIBRARY_PATH -u LD_PRELOAD -u PYTHONHOME -u PYTHONPATH \
        python3 "$S/bsfonts.py" "${fonts[@]}" &&
    sha256sum "${files[@]}" > "$stamp"
}

out="$(patch_fonts "$@" 2>&1)"
[ -n "$out" ] && printf '%s\n' "$out" > "$S/log.txt"

exec "$@"
