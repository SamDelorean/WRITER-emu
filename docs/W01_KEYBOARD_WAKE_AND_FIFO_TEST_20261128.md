# W-01 — prueba de teclado, wake del PIC y consumo de FIFO

Fecha: 2026-11-28  
Equipo: Vontar / Armbian  
Repositorio: `SamDelorean/WRITER-emu`  
Rama: `fix/irq1-ra2-wakeup`  
Commit del código ejecutado: `b825172be28e0cd080e5c048a2404271c64c99f9`  
Binario: `diag/writerdiag` (40,687,720 bytes; SHA-256 `dedb6c80b44b5d2c1128f3c5094507bac4429a5a1ea21b60b571422123bee562`)  
ROM: `akt_writer_v3.70_m27c801.bin` (SHA-256 `f4086f4c792f72b7ee7a1a32334f8a3df9e8dedee3eaa20071915adee1540da9`)

## Objetivo

Comprobar si una tecla real del modelo de matriz, inyectada por MAME durante la ventana posterior al reinicio periódico del Z180, cambia el estado del PIC y si el Z180 recibe/consume el evento. No modificar ROM, hardware ni lógica del emulador.

## Método

- MAME ejecutado a 50 Hz, con `-autoboot_script`, `-seconds_to_run 42`, `-log`, `WRITER_TRACE_PIC_PORTB=1` y `WRITER_TRACE_PIC_RAM=1`.
- Pulsación en frame 1760 (35.2 s): 2.4 s de duración; liberación en frame 1880 (37.6 s).
- Se muestrearon PC, SP, FIFO (`D0AD`, `D0AF`) y bytes de estado `D03C-D03D`.
- No se recompiló el emulador ni se modificó ningún archivo fuente/ROM. Las pruebas utilizaron directorios independientes de configuración/NVRAM/snapshots.

## Resultados

Se realizaron dos corridas independientes con el mismo instante y duración:

1. Tecla A: `ROW3 / R3C6`, entrada `R3C6 a/A`.
2. Código especial `0x0D`: `ROW2 / R2C4`, entrada `R2C4 codigo especial 0x0D` (interpretada provisionalmente como Enter; su leyenda física no está confirmada).

Ambas corridas produjeron la misma secuencia:

| Tiempo emulado | Evidencia |
|---:|---|
| 34.990112 s | PIC afirma Z180 `/RESET` (reinicio periódico). |
| 35.134644 s | PIC libera `/RESET`. |
| 35.2 s | Se inyecta A o el código `0x0D`; el Z180 está en PC `2419`, FIFO `D0AD=00`. |
| Durante la pulsación | RB3 cambia en las lecturas de PORTB; se registra actividad de teclado. |
| 35.666138 s | El PIC vuelve a afirmar Z180 `/RESET`. La relación causal exacta entre esta transición y la pulsación aún no está aislada. |
| 36.0 s (frame 1800) | PC `2568`, SP `D000`, `D0AD=01`: hay un evento pendiente en FIFO. |
| 37.6 s (frame 1880) | Se libera la tecla; `D0AD` sigue en `01`. |
| 37.685669 s | PIC libera `/RESET`. |
| 40.0 s (frame 2000) | PC `0E27` (SLP), SP `CFFA`, `D0AD=00`: el evento fue consumido. |

`D0AF` permanece en `00`; `D03C-D03D` permanece en `E1 E1` en los puntos muestreados.

## Conclusiones

1. **Confirmado:** la matriz MAME activa RB3 en el PIC cuando se pulsa una tecla.
2. **Confirmado:** tanto una tecla imprimible (A) como el código especial `0x0D` producen un evento que llega a la FIFO del Z180 (`D0AD: 00 → 01`) y posteriormente es consumido (`01 → 00`).
3. **No confirmado:** que la pulsación sea la causa directa del segundo pulso de `/RESET` a 35.666138 s. La proximidad temporal está registrada, pero el PIC ejecuta además su propia secuencia de espera y handshake.
4. **No resuelto:** la advertencia de memoria no desaparece ni se alcanza una interfaz distinta durante la ventana observada; el Z180 vuelve a `SLP` en PC `0E27`. La recepción/consumo de teclado no corrige el estado de memoria ni demuestra que la aplicación SHELL/BIOS esté disponible.
5. Por tanto, la hipótesis de que el ciclo de ~34.4 s sea simplemente una pantalla que espera una tecla para continuar **no queda respaldada**. El camino PIC-RB3 y el camino de entrada/FIFO del Z180 sí funcionan en esta prueba; el bloqueo de arranque sigue siendo el estado de memoria/aplicaciones.

## Evidencia en Vontar

- A temporizada: `diag/w01_A_timed_probe_20261128/error.log`  
  SHA-256: `7f68b1829b2de534aff17093172ed5d28088c29ba5cdd9d445b3b44c15475792`
- Código `0x0D` temporizado: `diag/w01_Enter_timed_probe_20261128/error.log`  
  SHA-256: `28f6affc4596f56f81b16de4f4efd0f9ad7a983e32281ed12de214b6272701cb`
- Control A tardío (después de entrar en SLP): `diag/w01_keyboard_A_late_20261128/error.log`
- Control A temprano: `diag/w01_keyboard_A_20261128b/error.log`

## Siguiente paso recomendado

Dejar de variar teclas por ahora. El teclado ya tiene evidencia funcional de extremo a extremo hasta el consumo de FIFO. Volver al bloqueo estructural: mapear U16/U17 SRAM de 256 KiB, separar EPROM/SRAM en el modelo y comprobar por qué el escaneo de bloques no crea el descriptor `SHELL` en `D0DF`. Mantener separado el análisis del PIC: si se necesita cerrar la causalidad del pulso a 35.666138 s, instrumentar específicamente las lecturas de PORTB en PC PIC `0xDD-0xE2` y `0xC7-0xD6`, sin alterar el comportamiento.
