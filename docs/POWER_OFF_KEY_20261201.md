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
