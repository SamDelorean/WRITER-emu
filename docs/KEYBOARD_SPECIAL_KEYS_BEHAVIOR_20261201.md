# Teclas especiales dentro de Quickwrite (2026-12-01)
Cada tecla se probo sola en arranque limpio (contrasena, 9F, F1) y luego a e i o u n. Montajes: qw4_20261201_130735_montageA.png y montageB.png (Drive writerdiag). Scripts Vontar: snap/qw3.lua, run_qw4.sh.

| Celda | Codigo | Efecto en Quickwrite |
|---|---|---|
| R0C1 | 8E | "Formatting" y luego "Sending Data" con barra de progreso (104 of 817): envio/transmision; interrumpe el texto |
| R1C1 | 9E | igual: Formatting / Sending Data (92 of 710), otra variante de envio |
| R1C2 | 9D | "Spell Check Complete"; consume la primera tecla (la "a") |
| R1C0 | 9F | vuelve al menu "Edit Quickwrite File / Select F1 to F8" |
| R2C8 | A7 | sale del editor a la pantalla F1-F8 |
| R7C7 | F8 | sale del editor a la pantalla F1-F8 |
| R1C7, R1C8, R2C2, R4C0, R4C2, R4C7, R4C8, R6C8, R7C0, R7C1, R7C2, R7C8 | 98 97 AD CF CD C8 C7 E7 FF FE FD F7 | sin efecto visible; el texto se escribe normal |
| R6C1 (bit2), R3C7 (bit3) con a 1 e 3 Return o | modificadores | no aparece nada; hipotesis: generan codigos >=0x80 que el editor (rango 0x20-0x7F) descarta, posible ruta de acentos |

Ninguna tecla produjo vocales acentuadas. El usuario indica que los acentos son una tecla previa que solo actua sobre ciertos simbolos: falta probar las teclas sin efecto visible seguidas de simbolos/teclas distintas a las vocales, y bit2/bit3 con otras teclas.
