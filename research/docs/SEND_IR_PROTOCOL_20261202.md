# Protocolo de salida Send (IR) de "The Writer" — para el receptor ATtiny

Fecha: 2026-12-02. Origen: ROM akt_writer_v3.70 (rutina 0680/06BA, app del editor) + captura del
emulador (WRITER_SEND_EDGES, qw44/qw45) decodificada con `tools/decode_send_ir.py`.
Estado de confianza: la codificación está VERIFICADA en el emulador (174/174 pares con L^AA);
las magnitudes de tiempo y frecuencia salen del emulador y deben confirmarse con osciloscopio en el equipo real.

## 1. Capa física
- Señal: línea **/RTS0** del Z8S180 (pin 45; bit 4 del registro CNTLA0, puerto 00h). Se maneja por software (bit-banging);
  no usa el UART (TDR0).
- **Medio físico: LED1 (óptico), NO el conector J1.** Continuidad medida (WRITER_RE_06, §6–7): /RTS0 (pin 45) → R22 (1 kΩ) → base de Q2
  (SOT-89 "P2", PNP de lado alto; R21 100 kΩ a +5 V mantiene el transistor apagado) → colector → R17‖R18 (≈50 Ω) → ánodo de LED1, cátodo a GND.
  Es decir: **/RTS0 bajo = LED encendido; /RTS0 alto = LED apagado** (polaridad deducida del tipo de transistor, no medida con osciloscopio).
- J1 (RJ 6 pines) no lleva la señal Send: su pin 3 es entrada (→ RXA0 vía inversor U20 y → RB2 del PIC) y su pin 4 sale de Q3 con TXA0 (UART0).
- Estado en reposo: RTS0 = 1 (alto), sin portadora.
- **Portadora**: para enviar un "0" el firmware conmuta RTS0 alto/bajo en un bucle de 31 iteraciones
  (`0664`: `OUT0 (00h),A ; OUT0 (00h),A ; ... OUT0 (00h),E`, A = RTS0 bajo, E = RTS0 alto).
  Cada iteración da un pulso bajo de ≈26 µs seguido de alto ≈26 µs: **periodo ≈52.08 µs (≈19.2 kHz)**, ciclo ≈50 %.
- Para enviar un "1" el firmware mantiene RTS0 alto (misma duración, sin pulsos).
- **Unidad de bit** (medida): ≈32.2 periodos de portadora ≈ **1.677 ms ≈ 596 baudios** (31 iteraciones + sobrecarga de llamada).
- Reloj CPU en el emulador: PHI = 3.072 MHz (cristal 6.144 MHz / 2). Si el equipo real tiene estados de espera distintos
  los tiempos pueden variar: medir.

## 2. Trama de byte (11 unidades, idle = alto)
| Unidad | Contenido | Nivel |
|---|---|---|
| 0 | bit de arranque | portadora ON |
| 1–8 | datos D0..D7 (**LSB primero**) | bit 0 = portadora ON, bit 1 = reposo (alto) |
| 9–10 | 2 bits de parada | reposo (alto) |
Equivale a UART 8N2 a 596 baudios con "portadora ON = nivel 0 lógico".
Entre bytes hay una pequeña pausa adicional (el firmware vuelve a llamar la rutina): inicio de trama a inicio de trama
**≈18.55 ms (mínimo, 2º byte de cada par)**, ≈18.8 ms habitual, hasta ≈19.4 ms (cada 4 tramas aprox. por fluctuación de bucles).
→ Sincronizar en el **flanco de arranque de cada trama** (primera ráfaga tras reposo ≥ 2 unidades), no por temporización global.

## 3. Estructura de carácter doble (redundancia)
Cada dato **L** se envía dos veces: primero **L**, luego **L XOR 0xAA** (rutina 06BA). El receptor puede:
- validar: `b2 == b1 ^ 0xAA`; si no, descartar el par;
- recuperar L de cualquiera de los dos.
Tras el segundo byte, el firmware puede insertar una espera (D077, rutina 052A) → fin de par con pausas variables.

## 4. Contenido enviado (capturas completas qw45; texto de prueba: estudiante "a", profesor "s", archivo "a", texto "hi")
Datos L sin los L^AA. Los dos modos envían la misma plantilla de página; cambian el fin de línea y el relleno.
Archivos de referencia (datos puros): `docs/captures/send_9e_computer_hi.bin` (700 bytes) y `docs/captures/send_8e_printer_hi.bin` (807 bytes).

**9E = Send to Computer — 700 bytes, 1400 tramas (700 pares, 700/700 válidos). Fin de línea = CR (0D). Sin relleno ni salto de página.**
```
"  Student : a" + espacios hasta col. 57 + "File : a" CR
"  Teacher : s" + espacios hasta col. 49 + "Date : Dec. 25, 2041 " CR     (fecha del RTC del emulador)
79 guiones CR
CR
"hi" CR                                    <- cuerpo del documento
79 guiones CR
(29 espacios)"Good Writing Checklist" CR
CR
"____  I capitalized words correctly." CR
"____  I used correct punctuation (end marks, commas, quotation marks)." CR
"____  I used the Spell Checker to check my spelling." CR
"____  I used exact and interesting language." CR
"____  I checked my writing carefully for sentence fragments and run-ons." CR
"____  I read my writing carefully and looked for ways to make it better." CR
```
**8E = Send to Printer — 807 bytes, 1614 tramas (807 pares, 807/807 válidos). Fin de línea = CR LF (0D 0A). Mismo contenido, pero:**
- después del cuerpo ("hi" CR LF) rellena con **líneas en blanco (CR LF repetido)** hasta llenar la página (≈53 líneas vacías) antes de la regla inferior y del checklist (el checklist queda al pie de la hoja);
- termina con **0x0C (Form Feed)**: expulsión/salto de página.
Las líneas de cabecera, reglas de 79 guiones y el checklist son idénticos.

Aclaración: el 0xFD visto al final de la primera captura corta (34 s) era un artefacto de decodificar una trama truncada; no aparece en las capturas completas.
- La plantilla (cabecera Student/Teacher/File/Date, regla y "Good Writing Checklist") la produce el firmware; el cuerpo es el texto escrito en el editor.
- Longitudes de línea: 79 columnas útiles (regla de 79 guiones).

## 4b. Asignación de teclas confirmada
- **9E (R1C1) = Send to Computer** (CR, 700 bytes, sin padding).
- **8E (R0C1) = Send to Printer** (CR LF, 807 bytes, relleno de página + FF).

## 5. Notas para el receptor (ATtiny)
- Un receptor IR integrado tipo TSOP (38 kHz) NO detectará 19.2 kHz; usar fotodiodo/fototransistor + filtro/detector
  de envolvente (o contar pulsos: ráfaga = ≥1 pulso en una ventana de ~1.5 periodos) y muestrear a mitad de unidad.
- Algoritmo sugerido: esperar ráfaga → ese es el arranque → muestrear cada 1.677 ms a +0.5, +1.5, ... +8.5 unidades (D0..D7,
  nivel "ráfaga presente" = 0) → comprobar stop (reposo) → emparejar L y L^AA.
- Tolerancia de tiempo: la unidad es ±0.5 % (reloj del emisor), sobra con el oscilador interno del ATtiny recalibrado.
- Lo que ve el receptor es la luz de LED1: durante un bit "0" el LED parpadea a ≈19.2 kHz (promedio ≈ medio brillo, ciclo ≈50 %);
  durante un bit "1" queda apagado. La luz es la portadora ON/OFF: el detector de envolvente entrega nivel alto = bit 0.
- LED1 es **infrarrojo** (indicación del usuario, a verificar en su momento con el componente): el receptor debe ser un fotodiodo/fototransistor sensible a IR (≈850–950 nm típico) con detector de envolvente para la portadora de 19.2 kHz.

## 6. Cómo reproducir la captura
1. Binario writerdiag con `WRITER_SEND_EDGES=<archivo>` (commit 872de83 en adelante).
2. Teclas: carpeta "hi"(…) → archivo → texto "hi" → 9E o 8E (scripts run_qw44.sh / run_qw45.sh en Vontar).
3. `python3 tools/decode_send_ir.py <archivo_flancos>` → tramas, pares válidos, hex de los datos.

## 7. Captura a TXT / PDF (equivalente a AS2K, sin compilar)
- AS2K guarda el texto enviado al PC como .txt y convierte el trabajo de impresión (PCL) a PDF con `as2k_pcl_to_pdf.py` (cupsfilter).
- Writer: `python3 tools/writer_send_capture.py <flancos.txt> [--out PREFIJO]` (o `--bin` con datos ya decodificados) →
  `PREFIJO.txt` (CR/CRLF → salto de línea; FF → salto) y `PREFIJO.pdf` (Courier, una página por Form Feed; sin dependencias).
  Valida los pares L^AA y avisa si la captura está incompleta.
- Flujo: emulador con `WRITER_SEND_EDGES` → script → .txt (Send to Computer, 9E) o .pdf (Send to Printer, 8E).
- Muestras: docs/captures/send_9e_computer_hi.txt y send_8e_printer_hi.pdf.
