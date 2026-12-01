# Referencia de capacidades de MAME para este proyecto

Fuente: https://docs.mamedev.org/commandline/commandline-all.html (consultado 2026-12-01) y pruebas propias en Vontar.
Objetivo: no tener que recordar detalles operativos; usar las funciones nativas de MAME antes que reimplementarlas.

## Grabación y capturas (nativas)
- `-aviwrite <archivo.avi>`: video (y audio) sin compresión. **Verificado aquí con `-video none -sound none -nothrottle`**:
  AVI rawvideo 240x36, ~60 fps (301 fotogramas en 5 s emulados). Convertir con `ffmpeg` (existe en Vontar: /usr/bin/ffmpeg) a mp4.
- `-mngwrite <archivo>`: animación MNG, sin audio. `-wavwrite <archivo>`: audio final a WAV.
- `-snapshot_directory <ruta>` (por defecto `snap`): carpeta de capturas y video; las rutas son relativas a ella.
- `-snapname <plantilla>`: por defecto `%g/%i` (`%g` = driver, `%i` = índice). Sin `%i` se sobrescribe.
- `-snapsize AxB`, `-snapview native|<vista>`, `-snapbilinear`/`-nosnapbilinear` (desactivarlo acelera la grabación).
- `-seconds_to_run`/`-str <s>`: detiene tras esos segundos **emulados** y guarda una captura al salir.
- `-bench <n>` = `-str n -video none -sound none -nothrottle`.
- En `writer.cpp`, `WRITER_UI_FRAME_FILE` vuelca el fotograma LCD a un PPM (útil desde Lua); las capturas deben guardarse **siempre en PNG**.

## Ejecución y automatización
- `-video none|soft`, `-sound none`, `-nothrottle`, `-skip_gameinfo`, `-rompath <ruta>`.
- `-autoboot_script <archivo.lua>` (alias `-script`) corre Lua tras el arranque; `-autoboot_delay <s>`.
- `-log` escribe `error.log`; `-verbose` diagnóstico; `-debug` + `-debugscript <archivo>` depurador con script.
- `-state <slot>`; `-statename <plantilla>`; `-nvram_directory <ruta>`.
- `-http`, `-console`, `-plugin <nombre>`; `-output console|network` (LED, p. ej. `led0 = 1`).
- `-record`/`-playback`/`-exit_after_playback`: grabar entradas y reproducirlas (no verificado en este proyecto).

## Notas
- La documentación oficial no dice cómo se comporta `-video none` con capturas; en pruebas propias `-aviwrite` sí graba.
- `-autoboot_command` exige modo de teclado natural; este driver inyecta teclas por Lua (`ioport.ports[...].fields[...]:set_value`).
- El tiempo de ejecución de pruebas debe quedar por debajo de ~35 s emulados por el reset periódico del PIC.
