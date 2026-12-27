# Corrección de fuentes de Blood Strike en Linux

[English](README.md) | [Русский](README.ru.md) | **Español** | [العربية](README.ar.md) | [हिन्दी](README.hi.md) | [简体中文](README.zh-CN.md)

Elimina los cuadrados vacíos (□, «tofu») que aparecen en lugar de los apodos estilizados (𝐀, 𝒜, 𝔸, …) en **Blood Strike** ejecutado con Proton en Linux.

## Por qué ocurre

Letras como 𝐞 (U+1D41E) se guardan en UTF-16 en dos mitades (`D835 DC1E`). Con Wine, el juego pide cada mitad por separado y la fuente no tiene glifo para ninguna. Véase [ValveSoftware/Proton#10486](https://github.com/ValveSoftware/Proton/issues/10486).

Todas las letras matemáticas comparten la primera mitad, `D835`, así que la segunda identifica la letra. El script modifica las fuentes de Proton:

- asigna `DC00`–`DFFF` a las letras matemáticas;
- hace invisibles las primeras mitades (`D800`–`DBFF`);
- añade desde las fuentes Noto los símbolos que faltan por debajo de U+FFFF;
- dibuja `•` en lugar del cuadrado para todo lo demás.

No se modifican los archivos del juego ni el código de Wine.

Antes: https://ibb.co/nsnw9VkR

Después: https://ibb.co/TqbmQ1f7


## Requisitos

- Python 3 y fontTools
- Fuentes Noto

Arch Linux: `sudo pacman -S --needed python-fonttools noto-fonts`

## Instalación

```sh
git clone https://github.com/Deathasty/bsfont-linux-fix ~/bsfont-linux-fix
chmod +x ~/bsfont-linux-fix/run.sh
```

Steam → Blood Strike → Propiedades → Parámetros de lanzamiento:

```
/home/USER/bsfont-linux-fix/run.sh %command%
```

Coloca alrededor las variables o programas que ya uses, por ejemplo:

```
RADV_PERFTEST=gpl,nggc /home/USER/bsfont-linux-fix/run.sh gamescope -f -- gamemoderun %command%
```

Las fuentes se parchean al iniciar el juego, y de nuevo tras una actualización de Proton o un cambio en el script. El resultado se guarda en `log.txt`.

Opcional: copia `cambria.ttc` de tu propio Windows junto a `run.sh` para que las letras se vean como en Windows. No lo subas al repositorio: es una fuente propietaria.

## Versiones de Proton

- **Proton Experimental:** comprobado en el juego.
- **Otras versiones en tu carpeta personal:** deberían funcionar, sin comprobar.
- **Versiones instaladas en el sistema (`/usr/share/steam`):** son de solo lectura y se omiten. Copia la versión a `~/.local/share/Steam/compatibilitytools.d/` y dale otro nombre en `compatibilitytool.vdf`.

## Limitaciones

- La mayoría de los emojis se ven como una letra al azar o `•`, porque su segunda mitad coincide con una letra matemática. Por ejemplo, 🥀 parece 𝕀 y 🗡 parece 𝗡. Una fuente no puede distinguirlos.
- Las fuentes cambian para **todos los juegos** que usen la misma versión de Proton.
- Editar fuentes no toca el juego, pero **no hay garantía** de cómo lo tratará el antitrampas. Úsalo bajo tu responsabilidad.

## Desinstalación

1. Quita `run.sh` de los parámetros de lanzamiento.
2. Restaura las fuentes originales (cambia la ruta si usas otra versión de Proton):

```sh
find "$HOME/.local/share/Steam/steamapps/common/Proton - Experimental/files/share" -name '*.ttf.orig' -exec sh -c 'mv "$1" "${1%.orig}"' _ {} \;
```

Con el Proton oficial también puedes usar «Verificar integridad de los archivos» sobre Proton en Steam.
