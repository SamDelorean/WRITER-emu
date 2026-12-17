# Falla y solución para el dispositivo físico (registro independiente)

## Falla
Tras Master Reset (ESC + Z) e ingreso de la contraseña ACE135, el equipo muestra SYSTEM INIT y luego
"Aborting App - Fatal Error / Missing Application BIOS, 0x203B".

## Causa
El firmware busca los 20 bloques de aplicación (firma 3C5A) en la dirección física 40000 (puntero E400).
En el archivo de ROM están en C0000-E0800, inalcanzables con un mapa plano porque C0000+ es SRAM.

## Solución (verificada en emulación)
`WRITER_REAL_MEMMAP=1 WRITER_ROM_A19_XOR_A18=1`: A19 de la ROM = A19 XOR A18
(física 40000-7FFFF -> archivo C0000-FFFFF). Resultado: SYSTEM INIT, "Welcome to the Writer", F1-F8,
Quickwrite y el editor con cursor y entrada de texto.

## Pendiente en hardware
Medir U5 pin 13 contra ROM pin 31 (A18) y contra GND, y U5 pin 12. Si el U5 no realiza el XOR, la
causa podría estar en el volcado o en un banco por latch/puerto (ver BLOCKER_MISSING_APPLICATION_BIOS_STATE_20261201.md).

## Capturas
Drive, carpeta writerdiag: `story_falla_sin_xor_20261201_085223_collage.png` y
`story_exito_con_xor_20261201_085223_collage.png` (más un PNG por pantalla en la subcarpeta story_*).

## Collages con pantalla inicial (20261201_090015)
Primera pantalla: "MEMORY ERROR WARNING!!! Data may be corrupted! Please download or backup data as soon as possible." (aparece en falla y en solucion).
- story_falla_sin_xor_conInicio_20261201_090015_collage.png: aviso, contrasena, MEM INIT, "Aborting App - Fatal Error / Missing Application BIOS,0x203B".
- story_exito_con_xor_conInicio_20261201_090015_collage.png: aviso, contrasena, MEM INIT, Welcome to the Writer, F1-F8 Available, Quickwrite, cursor.
Videos (Drive writerdiag): video_mame_<falla|exito>_<ID>.mp4 (MAME -aviwrite) y video_<falla|exito>_<ID>.mp4 (por cuadros).

## Videos (Drive writerdiag; Vontar: /mnt/sd/projects/WRITER_INSTRUCTOR/snap/)
- MAME nativo (-aviwrite, con pantalla inicial): video_mame_falla_20261201_090455.mp4, video_mame_exito_20261201_090455.mp4
- Por cuadros: video_falla_20261201_090148.mp4, video_exito_20261201_090148.mp4


## Confirmación en equipo físico (2026-12-16)
Prueba confirmada por el usuario directamente en el Writer físico:
- Mantener **ESC + Z** durante el encendido inicia el procedimiento Master Reset.
- La contraseña **ACE135** permite continuar con la recuperación.
- **Resultado: el equipo inicia correctamente.**

Esta prueba confirma físicamente la combinación de recuperación y el arranque correcto posterior. La identificación anterior de F1 + F2 queda descartada. No se atribuye esta confirmación, por sí sola, a una medición eléctrica específica del circuito de selección de bancos ROM.
