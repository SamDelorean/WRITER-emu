# Mapa del teclado físico (Writer Plus) frente a celdas y códigos de la ROM

Fuente: 8 fotos del teclado real (2026-12-02, no incluidas en el repo) cruzadas con la tabla de teclas de la ROM (0x964) y las pruebas del emulador.

## Disposición física (de las fotos)

- Fila superior: Esc, F1–F8 (rotuladas Folder1–Folder8), Delete File, Thesaurus, Spell Check, Quick Write, Pause, Send to Computer, Send to Printer, On/Off.
- Fila de números: 1–0, `-`/`_`, `=`/`+`, Back Space, Home.
- Fila QWERTY: Tab, Q–P, `[`/`{`, `]`/`}`, `\`/`|`, PgUp.
- Fila ASDF: Caps Lock, A–L, `;`/`:`, `'`/`"`, Enter, PgDn.
- Fila ZXCV: Shift, Z–M, `,`/`<`, `.`/`>`, `/`/`?`, Shift, ↑, End.
- Fila inferior: Option, Ctrl, Alt, `~`/`` ` ``, barra espaciadora, Apps., Score, Del, ←, ↓, →.

## Tabla de la ROM (corregida)

Entrada de 4 bytes en 0x964 + 4·idx: handler16, normal, shifted. idx = 15 + 16·R − C (celda RnCm).

## Teclas especiales confirmadas (código ↔ tecla física)

| Tecla física | Código | Celda | Evidencia |
|---|---|---|---|
| Esc | 1B | R6C6 | ESC en editor/menús |
| Enter | 0D | R2C4 | Return en todas las pruebas |
| Back Space | 08 | R5C4 | tabla ROM |
| Tab | 09 | R5C6 | tabla ROM |
| F1…F8 (Folder1–8) | CA, C5, D5, E5, EB, E3, D4, C4 | R4C5, R4C10, R5C10, R6C10, R6C4, R6C12, R5C11, R4C11 | lista F1–F8 (ROM 0x5298/0x531C) |
| Delete File | CB | R4C4 | menú de carpeta → "Delete File" |
| Quick Write | 9F | R1C0 | "Edit Quickwrite File" |
| Apps. | FE | R7C1 | menú Applications / con R6C1 abre Utilities |
| On/Off | A7 | R2C8 | apagado ("Powering Down...") |
| ↓ (flecha abajo) | FD | R7C2 | mueve el cursor en Utilities (qw26) |

## Leyenda en pantalla (R6C1+R4C15+K, handler 3731)

`ESC F1…F8 DEL THS SPL / QCK PAU S2C S2P ON / B N M < > ? SFT / CTL ALT ~ SPC APP INS DEL <- V ->`
Equivalencias: DEL = Delete File (primera) y Del (segunda); THS = Thesaurus; SPL = Spell Check; QCK = Quick Write; PAU = Pause; S2C = Send to Computer; S2P = Send to Printer; ON = On/Off; APP = Apps.; **INS = Score**; V = flecha abajo.

## Códigos especiales aún sin asignar a tecla física

8E (R0C1), 9E (R1C1), 9D (R1C2), 9B (R1C4), 98 (R1C7), 97 (R1C8), AD (R2C2), CF (R4C0), CD (R4C2), C8 (R4C7), C7 (R4C8), FF (R7C0), FA (R7C5), F9 (R7C6), F8 (R7C7), F7 (R7C8).
Pendientes de ubicar: Thesaurus, Spell Check, Pause, Send to Computer, Send to Printer, Home, End, PgUp, PgDn, Score, Del, ←, →, ↑ (FD = ↓ ya confirmada). Los modificadores (R2C9, R5C9, R6C1, R3C7, R4C15 en D088) corresponden a Shift ×2, Caps Lock, Ctrl, Alt y Option, sin asignar uno a uno.

## Corrección sobre el apagado

La tecla física On/Off es A7 (R2C8). El código **F8 (R7C7) no es la tecla Folder8** (esa es C4): es otra tecla física de la lista anterior, que la tabla del menú de carpeta enruta al mismo handler de apagado (4F4A). Falta identificar cuál es; mientras tanto `POWER_OFF_KEY_20261201.md` debe leerse con esta salvedad.

## Nota de método

Las pruebas con códigos candidatos de flecha (qw26: FD, FF, FA, F9, F7) mostraron que FF, FA, F9 y F7 cierran Utilities y FD baja el cursor; esto, junto a la leyenda de 3731, es la base para asignar el resto de teclas.

## Teclas Send (qw32, editor con texto "hi", archivo `a` en carpeta `hi`)

Candidatos de la fila R1/R0/R2 de la ROM, pulsados dentro del editor:

| Código | Celda | Resultado en pantalla |
|---|---|---|
| **9E** | R1C1 | "Formatting" → "Sending Data  0% … 154 of 700 … 100%" |
| **8E** | R0C1 | "Formatting" → "Sending Data  0% … 156 of 807 … 100%" |
| 9D | R1C2 | "Checking..." (revisión ortográfica) |
| AD | R2C2 | sin cambio visible (`hi_`) |
| 98 | R1C7 | sin cambio visible |
| 97 | R1C8 | sin resultado en la captura revisada |

Conclusión: **9E y 8E son las dos teclas Send** (Send to Computer / Send to Printer). Ambas formatean el texto y lo envían con la pantalla "Sending Data", pero con contadores distintos (700 vs 807 para el mismo texto), lo que sugiere dos formatos de salida (equipo vs impresora). Falta asignar cuál es cuál; 9D es Spell Check (en la leyenda AS2K 9B aparecía como SpellCheck: queda por reconciliar 9B/9D con Thesaurus/Spell Check).

## Captura e impresión (pendiente, requiere compilar)

writer.cpp no tiene hoy ninguna captura de la salida serie/IR/impresora (ni variable de entorno equivalente a las de AS2K). Para establecer el mecanismo como en AS2K hace falta un gancho en el emulador (TX de ASCI0/ASCI1 y, si aplica, el puerto de impresora) que vuelque los bytes a un archivo durante "Sending Data". Eso exige recompilar el binario de Vontar y por instrucción del usuario no se compila hoy. Mientras tanto queda la secuencia de prueba lista (qw32: carpeta hi → archivo a → texto hi → tecla 9E u 8E).


## Teclas Thesaurus / Spell Check / Score / Send (cerrado 2026-12-02, qw33)

| Código | Celda | Función | Evidencia |
|---|---|---|---|
| 9D | R1C2 | **Spell Check** | "Checking..." |
| 9B | R1C4 | **Thesaurus** | con "hi" en el editor: "No Suggestions - Press Esc to Exit Or Try Again Using the Root Word" |
| CF | R4C0 | **Score** (iScore) | "Good job! Your iScore is 0.0 / Add figurative language to improve your writing. Esc=Exit Enter=More Info" |
| 9E | R1C1 | **Send to Computer** | ver SEND_KEYS_CAPTURE_DESIGN_20261202.md (salida cruda, solo CR) |
| 8E | R0C1 | **Send to Printer** | idem (CR+LF, paginación, FF) |

Corrige la nota anterior: 9B no es Spell Check, es Thesaurus (la leyenda AS2K estaba equivocada para esa celda).

Sin efecto visible en el editor con texto "hi" (qw33): CD (R4C2), C8 (R4C7), C7 (R4C8), E7, FF (R7C0), FA (R7C5), F9 (R7C6). Probablemente Pause, Home, End, PgUp, PgDn, Del y flechas; sin asignar una a una.

## Teclas de cursor (qw34/qw35/qw36, 2026-12-02) - CERRADO

Pruebas con texto de 4 y 7 líneas (letras distintas por línea) y un marcador tras la tecla. El LCD redibuja solo desde la línea del cursor hacia abajo, así que la posición se deduce del marcador y de las líneas visibles.

| Código | Celda | Función | Evidencia |
|---|---|---|---|
| E7 | R7C? | **↑** | qw34: desde el final de 4 líneas la "a" cae en la línea 3; sin efecto en la línea 1 |
| FD | R7C2 | **↓** | qw35: desde el inicio la "a" cae en la línea 2 |
| F7 | R7C8 | **←** | qw34: "hai" en la línea 4; sin efecto al inicio |
| FF | R7C0 | **→** | qw35: "hai"; sin efecto al final |
| C7 | R4C8 | **Home** (inicio de línea) | "hs" al final de 7 líneas |
| 97 | R1C8 | **End** (fin de línea) | "hia" desde el inicio; sin efecto al final |
| C8 | R4C7 | **PgUp** (sube 3 líneas, col 0) | qw36: de la línea 7 a la 4; qw35: de la 4 a la 1 |
| 98 | R1C7 | **PgDn** (baja 3 líneas) | qw36: de la línea 4 a la 7; sin efecto en la última línea |
| CD | R4C2 | **Del** | "ai" al borrar la "h" |

Sin función en el editor sin modificador (ni al inicio, ni al final, ni a mitad del texto): F9, FA (parcial) y AD. Probables: Pause y teclas con acorde. F8 (código) se encamina al apagado como A7.

Correcciones: la entrada anterior que daba a 98 como PgUp y a C8 como inicio de documento era un artefacto del redibujado parcial del LCD. Las entradas de leyenda AS2K quedan solo como referencia.

## Modificadores (qw37/qw38, 2026-12-02)

Prueba: celda mantenida durante dos teclas (WRITER_MOD con ventana MODT/MODE) y luego la misma tecla sin modificador; también pulsación suelta antes de la tecla.

| Celda | Con letras (a, c) | Con dígitos (1, 2) | Asignación |
|---|---|---|---|
| R2C9 | mayúsculas ("hiACa") | "!@" | **Shift** |
| R5C9 | idéntico a R2C9 | idéntico | **Shift** (el otro; cuál es izquierdo y cuál derecho no se distingue en el emulador) |
| R4C15 | idéntico a R2C9 | idéntico | comporta como Shift al mantenerla; **Caps Lock u Option** sin decidir (en acordes con R6C1 abre las pantallas ocultas de hora y leyenda) |
| R3C7 | no escribe nada | no escribe nada | **Ctrl** (comandos, sin carácter) |
| R6C1 | no escribe nada | "Assignment Number #1" (cadena asignada) | **Alt** (da otros caracteres/cadenas; con Apps. abre Utilities; acordes del menú de carpeta) |

- Una pulsación suelta (tap) de cualquiera de las cinco celdas no cambia el texto siguiente: Caps Lock no se enclava con un tap en el emulador, así que el estado de Caps habrá que revisarlo con la leyenda de pantalla o con prueba de enclavamiento largo.
- Pendiente: decidir Caps Lock vs Option para R4C15, Pause (FA/F9/AD/F8) y cuál Shift es izquierdo/derecho.

## qw39: códigos sin asignar (F8, AD, FA, F9) — 2026-12-02
- F8 = **Power Off** ("Powering Down..." en el editor, luego vuelve al menú de archivos). Pendiente: celda física.
- AD, FA, F9: sin efecto visible; las 'a' siguientes salen minúsculas ("hiaa"). Ninguno es Caps Lock por tap.
- Caps Lock sigue sin localizar: taps de R2C9, R5C9, R4C15 y estos 3 códigos no enclavan. Siguiente (sin compilar): hold largo de R4C15 antes de la tecla, y revisar en la ROM del editor la lógica de D088 / handler 0D9A.

## Caps Lock = R5C5 (confirmado, qw40) — 2026-12-02
- ROM: en la tabla 0x964 solo la entrada idx 90 (R5C5) usa el handler 0D8C (`D088 ^= (DE)`, byte 0x20): es el único enclavamiento. Los demás handlers (0D68/0D94/0D9A/0DA4/0DBC) no tocan D088.
- Prueba CAPS1 (base + R5C5 + a + a): "hiAA" → un tap enclava mayúsculas. CAPS2 (segundo tap desactiva): pendiente de ver.
- Sin asignar tras esto: Pause y Option (R4C15, shift-like al mantener). Candidatos Pause entre códigos sin efecto: AD (R2C2), F9 (R7C6), FA (R7C5), FE (R7C1).
- CAPS2 (R5C5, a, R5C5, a, a) → "hiAaa": **R5C5 conmuta** (1er tap activa, 2º desactiva). Caps Lock cerrado.

## qw41: FE, E3, EB — 2026-12-02
- Sin efecto en el editor (tamaño de PNG 9446–9454, igual al caso "hiaa"; no se vieron las imágenes). Ninguno es Pause/Option visible ahí.
- Pause sigue sin ubicar: AD, F9, FA, FE no hacen nada en el editor. Probablemente solo actúa durante Send/impresión; se verificará con la captura de Send.
- Option sigue pendiente (R4C15, hold largo).

## qw42 (prueba A): R4C15 vs Alt vs Shift — 2026-12-02
- R4C15 mantenida: 'a' → 'A' (igual que Shift R2C9, PNG 9727 vs 9730). No es Alt.
- Alt R6C1 mantenida: 'a' y '1' no producen carácter visible (otro código/comando).
- Conclusión: **R4C15 = otro Shift** (tercer bit de shift en la matriz); no hay tecla Option distinta. Modificadores cerrados: Shift (R2C9, R5C9, R4C15), Caps R5C5 (conmuta), Ctrl R3C7, Alt R6C1.
- Pendiente solo Pause (prueba B: AD/F9/FA/FE durante Send).

## qw43 (prueba B): Pause durante Send — 2026-12-02
- 9E (Send to Computer) + AD / F9 / FA / FE: el envío sigue normal ("Sending Data", 154 de 700 al final); los 4 PNG casi idénticos (10569–10573 bytes). Ninguno pausa.
- **Pause: sin función observable en el emulador** con los códigos candidatos; no hay entrada de tabla distinta que la explique. Se deja como "sin función conocida" (probablemente sin uso en esta versión de firmware, o solo con hardware real).
- **Teclado cerrado** salvo Pause: letras/dígitos/símbolos, flechas, Home/End/PgUp/PgDn/Del, Spell Check, Thesaurus, Score, Send ×2, Power Off, Shift ×3, Caps, Ctrl, Alt.

## Send confirmado por captura — 2026-12-02
- R1C1 (9E) = Send to Computer; R0C1 (8E) = Send to Printer (qw45: 700 bytes CR vs 807 bytes CR LF + relleno + FF). Ver SEND_IR_PROTOCOL_20261202.md.
