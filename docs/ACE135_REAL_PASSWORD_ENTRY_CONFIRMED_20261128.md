# ACE135: contraseña real aceptada mediante inyección de teclado legítima (2026-11-28)

## Resumen ejecutivo

Se confirma, por primera vez, que la contraseña de Master Reset `ACE135` es
**aceptada por el firmware real** cuando se escribe tecla por tecla a través
del sistema de matriz/ioport de MAME (no mediante bypass de variables de
entorno), en un arranque normal que alcanza la pantalla `Enter Master Reset
Password` vía el chord real F1+F2 (`WRITER_TEST_MASTER_RESET_KEYS=1`).

Tras introducir las seis teclas y pulsar la tecla de confirmación (código
especial `0x0D` en R2C4), la pantalla progresa exactamente al bloqueo ya
documentado el 2025-11-25:

```
CTRL0: "Aborting App - Fatal Error"
CTRL1: "Missing ApplicationBIOS,0x203B"
```

Esto conecta directamente esta línea de investigación (arranque normal,
bloqueo PIC resuelto por Hallazgo 7, nuevo bloqueo periódico ~34.4s) con la
investigación previa de `docs/RECOVERY_STATUS_AND_NEXT_START_20261125.md` y
`docs/APPLICATION_BIOS_STORAGE_SCAN_20261125.md`: **el mismo bloqueo SRAM/EPROM
ya analizado es, con evidencia directa ahora, el verdadero siguiente obstáculo
también en el camino de arranque normal (no solo vía bypass de Master Reset).**

## Contexto y motivación

Tras el fix de Hallazgo 7 (ver `docs/HALLAZGO7_PATCH_APPLIED_20261128.md`) y la
documentación del nuevo bloqueo periódico de ~34.4s
(`docs/NEW_BLOCKER_PERIODIC_PIC_RESET_20261128.md`), una ejecución concurrente
(prueba W-01, commit `cd3e966`) refutó la hipótesis de "cualquier tecla
despierta el firmware" mediante inyección real de una tecla A y el código
especial `0x0D`, confirmando que llegan a la FIFO pero no resuelven el
problema de memoria por sí solos. Esa prueba recomendó pivotar hacia la
investigación SRAM/SHELL ya documentada.

Siguiendo esa recomendación, y reutilizando el trabajo de reverse engineering
de teclado ya cerrado (posiciones de matriz confirmadas en
`docs/RECOVERY_STATUS_AND_NEXT_START_20261125.md`), se diseñó una prueba para
escribir la contraseña real completa y confirmar si el firmware la acepta en
un arranque no bypasseado.

## Método

Script Lua (`-autoboot_script`) ejecutado sobre `writerdiag`, inyectando
pulsaciones a través de `machine.ioport.ports[...].fields[...]:set_value()/
:clear_value()`, **no** mediante códigos de tecla en bruto. Parámetros:

- `WRITER_TEST_MASTER_RESET_KEYS=1` (arranque normal, chord F1+F2 real; sin
  bypass de contraseña).
- `WRITER_TRACE_PIC_PORTB=1`, `WRITER_TRACE_PIC_RAM=1`.
- `-video none -sound none -nothrottle -log -skip_gameinfo`.
- `-seconds_to_run 32` (por debajo del ciclo periódico de reset de ~34.99s
  documentado en `NEW_BLOCKER_PERIODIC_PIC_RESET_20261128.md`, para no
  confundir el resultado con un reinicio).

Secuencia de teclas inyectadas, cada una mantenida 15 frames (~0.3s a 50Hz) con
15 frames de separación, empezando en frame 150 (~3s, después de que las 16
lecturas del chord F1+F2 se completen):

| Paso | Tecla | Campo ioport (nombre completo, no el código corto) | Puerto |
|---|---|---|---|
| 1 | A | `R3C6 a/A` | ROW3 |
| 2 | C | `R2C10 c/C` | ROW2 |
| 3 | E | `R0C10 e/E` | ROW0 |
| 4 | 1 | `R1C6 1/!` | ROW1 |
| 5 | 3 | `R1C10 3/#` | ROW1 |
| 6 | 5 | `R4C14 5/%` | ROW4 |
| 7 | ENTER (0x0D) | `R2C4 codigo especial 0x0D (handler 0D9A, sin leyenda fisica)` | ROW2 |

La tecla 7 es la misma que la prueba concurrente W-01 ya había identificado y
validado como alcanzando la FIFO; se reutiliza aquí como candidata natural de
"confirmar" (0x0D es el código ASCII de retorno de carro), sin inventar
hardware ni posiciones nuevas.

### Corrección metodológica durante la prueba

La primera ejecución (v1) falló los 6 lookups de campo con
`field R3C6 not found in ROW3`: los nombres de campo ioport en MAME son el
`PORT_NAME` completo tal como aparece en `writer.cpp` (p. ej. `"R3C6 a/A"`),
no el código corto `"R3C6"`. Se corrigió consultando directamente el código
fuente (`grep -n "R3C6\|R2C10\|..." src/mame/akt/writer.cpp`) y confirmando
los ocho `PORT_NAME` exactos antes de reintentar.

## Resultado detallado

### Evolución del buffer D03C-D041 y del estado del editor (D1E7/D1E9/D1EB/D1ED)

Al llegar a la pantalla de contraseña: `D1E7=D03C` (inicio buffer),
`D1E9=D03C` (cursor), `D1EB=0006` (contador de caracteres restantes),
`D1ED=008C` — coincide exactamente con lo documentado en
`RECOVERY_STATUS_AND_NEXT_START_20261125.md` línea 184.

Por cada tecla pulsada, `D1E9` (cursor) avanza una posición y `D1EB`
(contador) decrece en uno, confirmando que **el editor de contraseña
reconoce y procesa cada pulsación individual correctamente**:

| Tras tecla | D03C..D041 | D1E9 | D1EB |
|---|---|---|---|
| (inicio) | `00 E1 DD 6E FE DD` | D03C | 0006 |
| A | `61 00 DD 6E FE DD` | D03D | 0005 |
| C | `61 63 00 6E FE DD` | D03E | 0004 |
| E | `61 63 65 00 FE DD` | D03F | 0003 |
| 1 | `61 63 65 31 00 DD` | D040 | 0002 |
| 3 | `61 63 65 31 33 00` | D041 | 0001 |
| 5 | `61 63 65 31 33 35` | D042 | 0000 |

Nótese que el buffer queda en minúsculas ASCII (`61 63 65` = "ace"), porque
`KEYCODE_A/C/E` sin mayúscula sostenida produce minúsculas — es el
comportamiento normal del teclado PC emulado, no un error.

**`D1EB=0000` por sí solo NO dispara la comparación/envío.** Entre el frame
315 (tecla 5 liberada) y el frame 330 (antes de ENTER), el sistema permanece
en `PC=0E27` (SLP/idle) con las mismas excursiones periódicas ya documentadas
en `NEW_BLOCKER_PERIODIC_PIC_RESET_20261128.md` (`0D56`, `186D`/`1870`,
`0C00`/`0BDC`), sin visitar nunca `0x24B5` (comparación) ni `0x27C1`
(normalización a mayúsculas). Esto se verificó con trazado denso de PC
(cambio de PC registrado cada frame) entre los frames 300 y 500.

### Efecto de la tecla ENTER (0x0D, R2C4)

Al pulsar y soltar la séptima tecla (frames 330-345):

- El buffer `D03C..D041` cambia de `61 63 65 31 33 35` ("ace135") a
  `41 43 45 31 33 35` ("ACE135") — **confirma que la rutina de
  normalización a mayúsculas (`0x27C1`, ya identificada en
  `RECOVERY_STATUS_AND_NEXT_START_20261125.md` línea 131) se ejecutó**.
- El trazado de PC muestra una ejecución rica y muy distinta de la rutina de
  espera habitual: `07CF → 07D8 → 0575 → 0523/0525/0527/0521/0524/0526/052A/
  052E → 0400/0404/0406/0535 → 1146 → 114E → 1151 → 10E3 → 1015 → 10C5 →
  1010 → 07EF → 0E27`. Este patrón de bucle alrededor de `0520-0535` es
  consistente con la rutina de edición/visualización del prompt de
  contraseña procesando la tecla de confirmación, y el tramo `1146-1010` con
  el despachador de eventos ya documentado.
- Tras esa secuencia, el sistema vuelve a `PC=0E27` y retoma el patrón
  periódico ya conocido (`0D56`/`186D`/`1870`) sin señales de bloqueo nuevo
  ni de reinicio del PIC durante la ventana observada (hasta frame 1600,
  ~32s).

### Pantalla resultante (decodificada de las escrituras LCD `rs=1`)

Reconstruyendo el flujo completo de caracteres `rs=1` por controlador LCD a
lo largo de toda la ejecución:

**Controlador 0 (línea superior):**
```
Enter Master Reset Password
...
Aborting App - Fatal Error
```

**Controlador 1 (línea inferior):**
```
Password : []******
...
Missing ApplicationBIOS,0x203B
```

Es decir: el prompt de contraseña se mostró primero (con una máscara de
asteriscos, `Password : []******`, que no refleja el conteo exacto de
pulsaciones sino una máscara fija predefinida), y **después de la tecla
ENTER, la pantalla cambió exactamente al mensaje ya documentado el
2025-11-25**: `Missing Application BIOS, 0x203B` / `Aborting App - Fatal
Error`.

## Interpretación y conclusión

1. **La contraseña ACE135 es aceptada.** La comparación en `0x24B5-0x24BB`
   tuvo éxito: de no ser así, es de esperar que el firmware mostrara un
   mensaje de error o repitiera el prompt, no que avanzara a la gestión de
   aplicación/BIOS.
2. **La tecla de confirmación es necesaria.** `D1EB=0000` (six characters
   entered) no basta; se requiere una pulsación adicional — en esta prueba,
   el código especial `0x0D` en R2C4 — para que el firmware dispare la
   normalización a mayúsculas y la comparación. No se ha demostrado aún que
   `0x0D`/R2C4 sea *la única* tecla de confirmación válida (podría haber
   otras, p. ej. una tecla física "Enter" sin asignar todavía), pero sí que
   **es una tecla de confirmación válida**.
3. **El camino de arranque normal (sin bypass) converge en el mismo bloqueo
   SRAM/EPROM ya analizado.** Esto significa que el extenso trabajo previo
   de `APPLICATION_BIOS_STORAGE_SCAN_20261125.md` (índice de descriptor SHELL
   vacío en `0x12`/D0DF, mapeo lógico F000→físico 0x40000 esperando firma
   `3C 5A` y encontrando `FF 00` de EPROM crudo) es directamente aplicable
   aquí: **no es necesario seguir investigando el bloqueo periódico de
   ~34.4s como un obstáculo bloqueante en sí mismo** para seguir avanzando,
   porque ya existe una ruta (chord F1+F2 + ACE135 + confirmación) que llega
   más allá, al bloqueo real de fondo (SRAM/SHELL), dentro de la ventana de
   ~32s antes del próximo reset periódico.
4. Como ya advertían los documentos previos, **el bloqueo SRAM/EPROM no debe
   atacarse con una implementación de software (región SRAM separada y
   persistente) sin antes confirmar el mapa de hardware real** (`/CS1`,
   `/OE`, `/WE`, A0-A16, I/O1-I/O8), trabajo que permanece explícitamente
   pausado por Samuel.

## Evidencia conservada (VONTAR, fuera del repo público)

`/home/spc/projects/WRITER_INSTRUCTOR/diag/verified_ace135_real_password_20261128/`:
- `type_ace135.lua` (v1, con el bug de nombres de campo — conservado para
  trazabilidad del error).
- `type_ace135_v3.lua` (v2 corregido + v3 con trazado denso de PC y estado
  del editor D1E7/D1E9/D1EB/D1ED).
- `type_ace135_v4.lua` (añade la 7ª tecla ENTER/0x0D).
- `ace135_test_20261128.log` (v1, solo errores de lookup).
- `ace135_test_20261128_v2.log` (confirma relleno completo del buffer).
- `ace135_test_20261128_v3.log` (confirma D1EB cuenta 6→0, sin auto-envío).
- `ace135_test_20261128_v4.log` (confirma aceptación de contraseña y
  transición de pantalla — **el log decisivo de este hallazgo**).

SHA256 de cada archivo registrados junto a esta prueba (ver salida de
`sha256sum` en el historial de comandos de esta sesión).

## Próximos pasos sugeridos (sin iniciar sin confirmación de Samuel)

- Reconciliar este hallazgo con las pendientes de
  `docs/REVERSE_ENGINEERING_STATUS_20261126.md` (p. ej. cerrar la discrepancia
  F1/F2 R2C6/R6C6 vs. patrón 0x29/0x69, que sigue sin relación directa con
  este hallazgo).
- Evaluar si merece la pena identificar *todas* las teclas de confirmación
  válidas (¿existe una tecla "Enter" física dedicada, distinta de R2C4?).
- Retomar la discusión, ya extensamente documentada, sobre el mapa SRAM/EPROM
  real como el verdadero cuello de botella restante — sujeto a las
  limitaciones de hardware pausado.
