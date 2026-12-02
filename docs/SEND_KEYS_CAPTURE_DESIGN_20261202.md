# Teclas Send (9E / 8E): análisis estático y diseño de captura (sin compilar)

Fecha: 2026-12-02. Todo es análisis de ROM; no se compiló nada.

## 1. Mapa de la app del editor (clave para leer la ROM)

- Cada app de la ROM (0xC0000+) es una copia con distinto desplazamiento. Se identifican por la
  copia del despachador de tablas (firma `D1 C5 E5 4D 44 EB 5E 23 56`):
  C254D (app Password/Folders, lógico = archivo − 0xC0000 + 0x3000), **C4FD1 (editor)**,
  C8885, C9CB0, CC0F8, CDB34, D1643, D306A, D3CC9, D5B0D.
- App del editor: **archivo = lógico + 0xBFE00** (despachador lógico 51D1 ↔ C4FD1; "Formatting" lógico 52EF ↔ C50EF).
- Tabla de teclas del editor: archivo C3BA5 = lógico 3DA5 (entradas `[código][mod][handler16]`, el despachador compara el par con HL).

## 2. Entradas 9E y 8E

| Tecla/código | mod | handler | llama | callback (a 5307) | qué envía |
|---|---|---|---|---|---|
| 9E | 00 | 3E99 | 38CA | 38BE | cabecera (36A6) + texto 6054 crudo (382A) + relleno de página (37FB) |
| 9E | 04 | 3E9F | 38B8 | 38B2 | bloque (604E) crudo |
| 9E | 10 | 3E93 | 38AC | 38A6 | texto 6054 crudo, sin cabecera |
| 8E | 00 | 3EAB | 3918 | 3900 | LF tras CR (0134 L=0A) + cabecera + 6054 paginado a 56 líneas (B=38) + 3802 + FF |
| 8E | 04 | 3EB1 | 38FA | 38E8 | LF tras CR + bloque (604E) paginado a 56 |
| 8E | 10 | 3EA5 | 38E2 | 38D0 | LF tras CR + 6054 paginado a 60 (B=3C) + FF |

Los bits mod 04 y 10 son bits de D088 (modificadores); cuál es cuál queda por confirmar con WRITER_MOD.

## 3. Conclusión Computer vs Printer

- **9E = Send to Computer**: salida cruda, solo CR (0D), sin paginar ni FF.
- **8E = Send to Printer**: fija CR→CR+LF (0134, L=0A), corta en líneas por página (56 o 60) y emite FF (0C).
- Evidencia dinámica coherente: "Sending Data 154 of 700" (9E) frente a "156 of 807" (8E) para el mismo texto "hi" (8E añade LF, relleno de página y FF).
- Texto de la ROM: "send Journal to computer or printer via Send keys" (CAAA0).
- Confianza: alta por el código de formato; la asignación física (cuál tecla impresa dice Computer) se confirma capturando la salida.

## 4. Ruta de datos común (ambas teclas)

1. Wrapper `5307` (editor): pasa 1 "Formatting" ejecuta el callback con un sumidero contador (52E5, cuenta en C464); pasa 2 "Sending Data" lo ejecuta con sumidero 52C5, que llama al vector **0150 = 06BA**, con progreso "n of total".
2. Pila de sumideros en ROM: 0130 (putc) → sumidero actual (D047/D045); 013C push, 0138 pop, 0134 fija el carácter extra tras CR (D044).
3. **06BA** envía el byte L con 0680 y después `L XOR AA` con 0680 (eco de control), y luego llama a la rutina 052A (espera/retardo) si D077≠0.
4. **0680** es un transmisor serie por software: 9 bits por byte (arranque + 8 datos), lee CNTLA0 (puerto 00h), manipula el **bit 4 (RTS0)** con `OUT0 (00h)`, con retardo 0664 por bit (DI durante el byte). No usa TDR0.
5. Rutas distintas y NO usadas por Send: 0769 (TX por TDR0/ASCI0) y 1B0A/1AE0 (paquetes AA 55 C3 3C, "Please download"), 0178/07B8 (apila 0769 como sumidero).

Hipótesis: RTS0 (CNTLA0 bit 4) excita el emisor IR/puerto de impresión; falta confirmar el pin en esquema (consistente con ASEXT0/0777 IR y el menú "Set IR Delay" en C102F).

## 5. Diseño de captura (para compilar mañana)

Objetivo igual que AS2K (variable de entorno → archivo), en `src/mame/akt/writer.cpp`:

- `WRITER_SEND_FILE=<ruta>`: vuelca los bytes enviados por el enlace Send.
- `WRITER_SEND_RAW=<ruta>` (opcional): log de flancos (tiempo, nivel) de RTS0 para depurar.
- Punto de captura preferido: **nivel de byte en la entrada de 06BA/0680** (registro L). Dos implementaciones, por orden:
  1. Hook de PC: `m_maincpu->debug()->set_instruction_hook()` (o breakpoint interno) en lógico 0x0680 cuando CBR/BBR mapean ROM común; escribir `L` al archivo; filtrar el segundo byte de cada par (el `^AA`): guardar solo los bytes impares (primero de cada par) o ambos con marca.
  2. Decodificador de flancos: si el core z180 expone RTS0 (verificar en el árbol MAME de Vontar, el repo solo tiene writer.cpp), muestrear la línea con el reloj de CPU y reconstruir bytes 9 bits.
- Salida: archivo binario + `.hex` con separación de pares; cada línea con marca de cuadro.
- Parámetros de prueba (sin cambiar): teclas del editor con texto conocido ("hi"), Send 9E y 8E por separado, con WRITER_MOD 00/04/10, comparar longitudes 700/807 con los bytes capturados.

## 6. Prueba de hoy sin compilar (binario existente)

Script Lua en snap/ (p.ej. qw33.lua) con el depurador de MAME ya incluido: `-debug -debugger none` y `debugger:command("bpset 680,1,{tracelog \"%02X\\n\",l ; g}")`. Si el binario de Vontar no admite depurador, queda esperar a compilar. Es una verificación de viabilidad, no obligatoria.

## 7. Pendiente

- Confirmar físicamente 9E=Computer / 8E=Printer con la salida capturada.
- Mapear bits mod 04/10 a teclas de D088.
- Confirmar el pin de RTS0 en el esquema (U5 / emisor IR).

## 8. Resultado de la captura (qw44, binario compilado 2026-12-02 con WRITER_SEND_EDGES)
- RTS0 sí conmuta durante Send (≈134 000 flancos en 6.7 s para 9E y para 8E; el test termina antes de acabar el envío).
- **No son bits directos: es una portadora.** Flancos cada ≈26 µs (periodo ≈52.08 µs ≈ 19.2 kHz) agrupados en ráfagas de 32·k pulsos separadas por pausas. Unidad de bit ≈ 32.2 pulsos ≈ 1.677 ms (≈596 baudios). Ráfagas de 32/64/96/128/192 pulsos = 1/2/3/4/6 bits "encendidos". Esto coincide con un emisor IR modulado (LED J1), no con un UART.
- 9E y 8E arrancan con el mismo preámbulo (misma secuencia 193,64,64,32,97 pulsos repetida) y dan ≈935 ráfagas cada una en el tramo capturado; diferencias entre 9E y 8E aún no analizadas.
- Decodificación de bytes: probado UART 8–11 bits/trama, ambas polaridades y ambos órdenes de bit sin hallar la relación L / L^AA esperada; falta fijar el esquema de trama (posible codificación por posición de pulso). Herramientas: tools/send_edges_lib.py y tools/send_edges_scan.py (barrido de parámetros).
- Pendiente: acotar el preámbulo y la trama con el código 0680 (9 bits por byte) y comparar 9E vs 8E byte a byte.

## 9. Codificación resuelta y primer decode (qw44)
- ROM 0680: por byte, 1 bit de arranque (portadora ON), 8 bits de datos LSB primero (bit 0 = portadora ON, bit 1 = en reposo/alto), 2 bits de parada en reposo; unidad = 31 bucles de portadora (~32.2 pulsos × 52.08 µs ≈ 1.677 ms). Cada dato L se envía seguido de L^AA.
- Decodificador: tools/decode_send_ir.py (usa tools/send_edges_lib.py). Resultado qw44 (34 s, envío truncado): 349 tramas, 349 bits de arranque correctos, **174/174 pares con L^L2 == AA**.
- Contenido recibido al inicio de ambos envíos (9E y 8E, idénticos en este tramo): `20 20 "Student : a"` + espacios (cabecera de la salida). Falta el cuerpo ("hi") y la diferencia 9E/8E; qw45 repite con 120 s.

## 10. Resultado final (qw45, 120 s): Computer vs Printer CONFIRMADOS por captura
- 9E → 700 bytes, fin de línea CR, sin relleno: **Send to Computer**. 8E → 807 bytes, CR LF, líneas en blanco de relleno de página y Form Feed (0x0C): **Send to Printer**. Pares L/L^AA: 700/700 y 807/807 válidos.
- Texto "hi" localizado en ambos tras la cabecera. Detalle completo y archivos de datos en docs/SEND_IR_PROTOCOL_20261202.md y docs/captures/.
- El 0xFD de la primera captura era artefacto de trama truncada.

## 11. Medio físico de Send: LED1 (resuelto con la continuidad medida)
/RTS0 (Z180 pin 45) → R22 → base de Q2 (PNP) → LED1 (ver WRITER_RE_06 §7 en Drive). Send sale por el LED, no por J1. Detalle y polaridad en SEND_IR_PROTOCOL_20261202.md §1.
