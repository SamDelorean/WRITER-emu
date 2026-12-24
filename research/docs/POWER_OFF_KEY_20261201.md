# Tecla de apagado (R2C8 / A7 y R7C7 / F8) - tratada por separado

Hipotesis de trabajo (usuario + pruebas qw9/qw10): estas dos teclas NO son "salir del editor" sino apagado (On/Off).

Evidencia:
- Desde el editor, ambas llevan a "Powering Down..." en la pulsacion siguiente (~22 frames), no por inactividad.
- Durante "Powering Down..." el equipo ignora teclas (CA y D se perdieron en qw10).
- Despues aparece la lista F1-F8 sin reinicio de emulacion.
- El guardado del archivo (bloque 3C5A len 0x40+chars) ocurre en este apagado.

Pendiente:
- Confirmar si hay otra via de salida/guardado sin apagar (a probar con qw11 y otras teclas).
- Medir si existe apagado por inactividad (editor quieto N segundos emulados).
- Determinar que tecla o evento enciende el equipo y que pantalla muestra al reencender.
- Aclarar por que A7 y F8 son dos celdas distintas con el mismo efecto.

Estado: hipotesis, confianza media-alta; sin confirmacion de hardware.

## Resultado de discriminacion A7 (R2C8) vs F8 (R7C7) - qw12 G1..G4 y qw9 D1/D2

Probadas en 3 contextos (editor, campo "Enter Folder Name", menu K/N): ambas dan la MISMA secuencia visible: "Powering Down..." -> "Welcome to the Writer / Copyright 2003, AKT Inc. / Ver 3.70" -> lista F1-F8. Volcados de SRAM identicos salvo 1-2 bytes en RAM de trabajo (C D08C/D, probablemente el ultimo codigo de tecla). Conclusion: **misma funcion (apagado + rearranque)**, con dos teclas fisicas / dos entradas de la tabla (A7 con handler 0x0D68, F8 con handler 0x0D94). Confianza alta para estos contextos; no probado: QuickWrite, spell check, otras pantallas.

Nota: el equipo reenciende solo en el emulador (Welcome Ver 3.70) tras ~4 teclas de relleno.

## Reabrir archivo (qw11)
Tras el rearranque: F1 muestra el menu de la carpeta con la lista de archivos (`>a` a la izquierda) y `K = Keyboarding / N = New File`. Return abre el archivo "a" en el editor con el texto "hi" intacto: **los archivos persisten tras apagado**. La tecla D (R3C10) en ese menu no tuvo efecto visible (no borra desde ahi); "Delete File/Folder" estara en otra pantalla.

> Nota 2026-12-02: con las fotos del teclado se confirma que la única tecla On/Off es A7. El código F8 (R7C7) no es la tecla Folder8 (C4); es otra tecla por identificar. Ver KEYBOARD_PHYSICAL_MAP_20261202.md.
