# Nuevo bloqueo tras el Hallazgo 7: ciclo periódico de ~34.4s con /RESET del PIC

**Fecha:** 2026-11-28. **Contexto:** descubierto al extender la verificación del
parche del Hallazgo 7 (`docs/HALLAZGO7_PATCH_APPLIED_20261128.md`) de 30s a
90s de corrida emulada. El bloqueo original (bucle de ~2.016s, documentado en
`docs/BOOT_STALL_PIC_RESET_LOOP_20261127.md`) sigue resuelto; esto es un
fenómeno **distinto**, visible solo ahora porque antes el sistema nunca
avanzaba lo suficiente para llegar a este punto.

**Estado: NO es necesariamente un bug.** La evidencia reunida hasta ahora
apunta a que es el comportamiento normal y esperado del firmware mientras
espera una pulsación de tecla del usuario en la pantalla de advertencia de
memoria. Falta confirmarlo inyectando una tecla real. Este documento reúne
todo lo necesario para que la próxima intervención (automática o de Samuel)
lo confirme o lo descarte.

## 1. El fenómeno observado

Arranque normal, sin bypass, con el parche del Hallazgo 7 aplicado, 90s
emulados, trazas `WRITER_TRACE_PIC_PORTB=1`:

- `/RESET` del Z180 se pulsa **tres veces** en 90s, con un periodo exacto y
  reproducible: **34.407s** entre cada pulso (medido dos veces, idéntico en
  ambas: t=0.583s→34.990s y t=35.134s→69.541s).
- Cada vez que esto ocurre, la pantalla del LCD se **redibuja desde cero con
  el mismo mensaje exacto**, carácter por carácter (120 bytes `rs=1`
  idénticos en los tres segmentos del log): `"MEMORY ERROR WARNING!!! Data
  may be corrupted! Please download or backup data as soon as possible."`
- No hay progreso entre ciclos: el sistema no avanza a ninguna otra pantalla
  ni estado tras el reset; simplemente repite el mismo ciclo.
- No hay crash, ni excepción, ni corrupción de estado visible en el log
  (22706 líneas revisadas completas para el run de 90s).

Logs completos guardados en VONTAR:
`/home/spc/projects/WRITER_INSTRUCTOR/diag/verified_hallazgo7_20261128/error_90s.log`
(y `build_post_patch.log`, `error_patch_test.log` del run de 30s).

## 2. Causa identificada en el disassembly del PIC (alta confianza)

Fuente: `willem/ghidra_writer/analysis_20261121/out/pic_disassembly.txt`
(direcciones de **palabra PIC**, no de byte; mismo dump ya usado en
`docs/hardware/PIC16C54C_U11_ANALYSIS.md`).

El bucle principal (`0x082–0x0E2`, ya descrito en la Sección 2 de ese
documento) tiene **dos** esperas secuenciales con timeout antes de volver a
`0x082`:

1. **Primera espera (`0xAC–0xB3`):** contador de 128 iteraciones (`0x0F` <-
   `0x80`) esperando `RB7=0` (TXA1 bajo). Esta es la espera que arreglamos
   en el Hallazgo 7 -- antes del parche, el Z180 jamás bajaba TXA1 a tiempo,
   así que esta espera siempre se agotaba y saltaba directo a `0xD7`, dando
   el periodo de ~2.016s del bloqueo original. Con el parche, esta condición
   ahora se cumple rápido y el flujo avanza a `0xB4` (transmite los 4 bytes
   de `0x08–0x0B` por RB0, ya documentado en la Sección 3 del análisis del
   PIC) y entra a la **segunda espera**.

2. **Segunda espera (`0xBC–0xD5`), nunca antes alcanzada en una corrida
   normal:** reconfigura OPTION/TMR0, limpia RAM `0x0E`, y entra a un bucle
   anidado: pulsa RA2 (`/INT1` -- el heartbeat que ya veíamos en los logs),
   llama a la rutina de perfil `0x59` (re-afirma el estado "RESET CLEAR"),
   evalúa de nuevo `(PORTB & 0x82) == 0x80` (la misma expresión de la
   Sección 4 del análisis del PIC, aquí usada una **segunda vez**, con
   semántica propia). Si se cumple, salta a `0xD6`→`0xD7`. Si no, sigue
   revisando `TMR0` (timeout corto, 8 bits) anidado dentro de un contador
   `0x0E` (timeout largo) que se decrementa en cada vuelta de `TMR0`. Cuando
   **ambos** se agotan, también cae a `0xD7`.

   **Conclusión clave: `0xD7` se alcanza SIEMPRE, tanto si la condición se
   cumple como si no.** En `0xD7` el firmware llama a `0x62` y luego a
   `0x6B` -- dos rutinas de "perfil de puertos" (ya señaladas como
   pendientes de reconstrucción en la Sección 2 del análisis del PIC,
   líneas `0x059`, `0x062`, `0x06B`). `0x6B` fija `TRISA=0` (todo salida) y
   `PORTA=0x00`, forzando `RA1=0` -- **esto es exactamente el pulso de
   `/RESET` que vemos en el log.**

3. **Tras el reset (`0xDD–0xE2`):** el firmware llama a varias rutinas
   auxiliares y luego **evalúa `RB3`** (`BTFSC PORTB,#3` en `0xE0`). Según
   la propia instrumentación ya existente en `writer.cpp`
   (`WRITER_TRACE_PIC_PORTB`, línea con `RB3=KEY`), **RB3 está etiquetado
   como la señal de teclado**. Si `RB3` está activo, continúa a `0x82`
   (reinicia todo el ciclo principal desde el top); si no, repite el tramo
   `0xDD` esperando.

### Hipótesis principal

El ciclo completo de ~34.4s que vemos es la duración de la **segunda
espera** (`0xBC–0xD5`, con su doble timeout TMR0+RAM `0x0E`), que antes del
Hallazgo 7 **nunca se alcanzaba** porque la primera espera (`0xAC–0xB3`,
~2.016s) siempre fallaba primero. No es necesariamente un bug nuevo: es la
misma máquina de estados de siempre, ahora progresando un paso más, y
**reiniciando el Z180 como parte normal de su propio ciclo de reintento/
resincronización mientras espera que el usuario reconozca la advertencia de
memoria con una tecla (`RB3`)**. Si esto es correcto, en hardware real el
usuario vería la pantalla de advertencia, el sistema se "respira" cada
~34s (retransmite los 4 bytes, resetea brevemente el Z180, vuelve a
dibujar el mismo mensaje) hasta que se presiona una tecla, momento en el
cual debería progresar a otra pantalla.

**Esto todavía no está confirmado.** Es la hipótesis mejor sustentada por
el código, no un hecho verificado.

## 3. Qué falta para confirmar o descartar esta hipótesis

1. **Inyectar una pulsación de tecla real durante la pantalla de
   advertencia** (vía el input de MAME para el driver `akwriter`, no una
   traza) y comprobar si el sistema progresa a otra pantalla en vez de
   repetir el ciclo de 34.4s. Requiere revisar el mapeo de teclado ya
   trabajado en `tools/buscar_teclado.py`, `tools/gen_keyboard_ports.py` y
   los scripts Ghidra `tools/ghidra/WriterKeyboard*.java` para saber qué
   tecla/entrada de MAME corresponde a RB3 en este contexto.
2. **Confirmar con `WRITER_TRACE_PIC_RAM`** (ya existente) correlacionado
   con `WRITER_TRACE_PIC_PORTB` en una corrida de ~40s: ver el valor exacto
   de `TMR0` y RAM `0x0E` en el momento de llegar a `0xD7`, para confirmar
   que el timeout se agota por la vía `0xCD–0xD5` (doble timeout) y no por
   la vía de éxito `0xC7–0xCA` (condición `(PORTB&0x82)==0x80` cumplida) --
   ambas dan el mismo resultado observable (reset) pero con causas
   completamente distintas, y el tratamiento sería diferente si la
   condición SÍ se cumple pero el firmware resetea de todos modos (eso sí
   sería más sospechoso de bug).
3. **Revisar si hay una tecla "reconocer" esperada específicamente**, dado
   que el mensaje dice literalmente "Please download or backup data as
   soon as possible" -- en hardware real podría requerir una secuencia de
   teclado específica (no cualquier tecla), o incluso una acción externa
   (conexión serie para volcar datos) antes de continuar.
4. **Descartar WDT real del PIC como causa alternativa:** el vector de
   reset del PIC (`0x1FF → 0x074`) comienza con `CLRWDT` (ver línea 074 del
   disassembly), confirmando que el watchdog SÍ se usa en este firmware,
   pero el período nominal del WDT del PIC16C54C (~18ms típico, sin
   prescaler porque `OPTION=0x20` asigna el prescaler a TMR0, no a WDT) es
   ~1900x más corto que los 34.4s medidos -- por lo que el WDT real casi
   seguro NO es la causa directa de este ciclo. Se deja aquí documentado
   para no tener que redescartarlo en el futuro.

## 3.1. Primera prueba (2026-11-28, misma sesión): `WRITER_TEST_PIC_RB3_HOLD`

Se añadió un hook de prueba opt-in (`WRITER_TEST_PIC_RB3_HOLD=1`, commit
`b825172`) que fuerza RB3 (keyboard-wake) alto durante **toda** la corrida,
como primera prueba gruesa de la hipótesis. Resultado en VONTAR, 90s
emulados, mismas trazas:

- El primer reset sigue ocurriendo exactamente igual, en t=34.990112s
  (idéntico al run sin el hook) -- confirma que RB3 **no** afecta la
  duración de la segunda espera (`0xBC–0xD5`), consistente con el análisis
  de código (esa espera no consulta RB3).
- Pero después de ese reset, **toda actividad del PIC se detiene por
  completo**: cero pulsos de `/INT1`, cero `T0CKI`, cero escrituras a
  PORTB, durante el resto de los 89s reales de la corrida (el emulador
  reporta que sí siguió corriendo a 1206% de velocidad -- no es un cuelgue
  del proceso, es silencio real de E/S). El log se corta en
  t=35.021362s, línea 8710.
- `FINAL PC=11EA` -- **distinto** del `0x0E27` de todas las corridas
  anteriores (con o sin el parche del Hallazgo 7, con o sin este hook).
  El Z180 llegó a una dirección nueva, no vista antes.
- Solo **120** escrituras `rs=1` en total (un solo dibujado de pantalla,
  no tres como en la corrida base de 90s sin el hook).

**Interpretación, con una advertencia importante:** el cambio de
comportamiento (PC nuevo, silencio total) confirma que RB3 sí influye en
el firmware -- pero esta prueba **no aísla bien la hipótesis original**,
porque mantuvimos RB3 alto desde `t=0`, no solo durante la espera en la
pantalla de advertencia. La Sección 2 del análisis del PIC ya documenta
que el despacho principal (`0x083–0x099`) también consulta RB2/RB3 **al
principio de cada pasada** para elegir rama -- con RB3 siempre en 1 desde
el arranque, el PIC recorre un camino de código distinto durante **toda**
la corrida, no solo en la cola posterior al reset (`0xDD–0xE2`). No se
puede distinguir todavía si el PC nuevo y el silencio se deben a progreso
real (bueno) o a que el PIC quedó atrapado en una rama de código nunca
antes ejercida y no modelada con fidelidad (desconocido). Archivo completo:
`verified_hallazgo7_20261128/error_90s_rb3hold.log` en VONTAR.

**Próxima prueba recomendada (más limpia):** retrasar la activación de
`m_test_pic_rb3_hold` hasta después del primer dibujado de pantalla (por
ejemplo, activarlo solo tras detectar la primera escritura `rs=1`, o tras
el primer `RESET CLEAR`), para simular una tecla presionada *solo* durante
la espera en la pantalla de advertencia, sin alterar el despacho inicial
del PIC. Esto aislaría correctamente la hipótesis original.

## 4. Lo que NO cambia

- El Hallazgo 7 (parche en `z180asci.cpp`) sigue siendo correcto y sigue
  resuelto: el bucle original de ~2.016s (que impedía CUALQUIER progreso,
  incluyendo dibujar texto) no vuelve a aparecer. Este es un fenómeno
  posterior, en una capa de comportamiento que antes era inalcanzable.
- El trabajo físico/hardware sigue pausado, sin tocar, por indicación de
  Samuel.
- No se modificó ningún archivo de código en esta intervención; solo
  análisis de logs ya generados y lectura del disassembly del PIC
  (ya existente en VONTAR, sin re-dumpear nada).


## 5. Resultado de W-01: teclado y FIFO (2026-11-28)

La prueba dirigida está documentada en `docs/W01_KEYBOARD_WAKE_AND_FIFO_TEST_20261128.md`. Dos corridas independientes (A en R3C6 y código especial 0x0D en R2C4), inyectadas en frame 1760 / 35.2 s, muestran la misma secuencia: el PIC libera el reset periódico a 35.134644 s; RB3 refleja la tecla; se observa un segundo pulso PIC→Z180 /RESET a 35.666138 s; la FIFO del Z180 pasa de D0AD=00 a 01 y luego vuelve a 00; a 40 s el Z180 está otra vez en SLP (PC=0E27). La relación causal exacta entre tecla y segundo pulso requiere instrumentación adicional.

**Conclusión revisada:** no queda respaldada la hipótesis de que el ciclo de ~34.4 s sea simplemente una pantalla que espera una tecla para continuar. El camino de detección RB3 y la recepción/consumo de eventos de teclado sí funcionan; la advertencia de memoria permanece y el firmware vuelve a SLP. El siguiente bloqueo prioritario sigue siendo el mapa/contenido SRAM y la búsqueda del descriptor SHELL, no la matriz de teclado.

## 5.1. Nota de reconciliación (misma sesión interactiva, tras W-01)

Esta sección se escribió en paralelo por una ejecución automática horaria de
la tarea programada mientras esta sesión interactiva trabajaba en la Sección
3.1 (el hook `WRITER_TEST_PIC_RB3_HOLD`, commits `b825172`/`5e486c3`). Ambas
líneas de trabajo investigaban la misma hipótesis por caminos distintos:
esta sesión iba a refinar el hook (retrasar la activación hasta después del
primer dibujado de pantalla, para aislar correctamente la variable), pero
W-01 ya respondió la pregunta de forma más limpia y directa, inyectando
teclas reales vía el sistema de entrada de MAME en vez de forzar RB3 por
variable de entorno -- y con mejor resultado: confirma que el camino
PIC-RB3-FIFO funciona de extremo a extremo, pero que **la tecla no resuelve
la advertencia de memoria ni hace avanzar el arranque**.

**Esto hace innecesaria la prueba "retrasada" planeada al final de la
Sección 3.1** -- W-01 ya la responde con un método superior (tecla real,
no una señal forzada). El hook `WRITER_TEST_PIC_RB3_HOLD` se deja en el
código (es inofensivo, opt-in, documentado) por si resulta útil para otra
prueba futura, pero no se seguirá puliendo con este objetivo.

**Prioridad revisada, siguiendo la recomendación de W-01:** dejar de
investigar la matriz de teclado para este bloqueo. El siguiente paso es el
mapa/contenido de la SRAM de 256 KiB (U16/U17) y por qué el escaneo de
bloques no crea el descriptor `SHELL` en `D0DF` -- ver
`docs/W01_KEYBOARD_WAKE_AND_FIFO_TEST_20261128.md` para el detalle completo
y la evidencia (logs con SHA256 en VONTAR, directorio `diag/w01_*`).
