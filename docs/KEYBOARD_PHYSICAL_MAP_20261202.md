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
