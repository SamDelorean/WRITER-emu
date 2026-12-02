# Protocolo de salida Send (IR) de "The Writer" — para el receptor ATtiny

Fecha: 2026-12-02. Origen: ROM akt_writer_v3.70 (rutina 0680/06BA, app del editor) + captura del
emulador (WRITER_SEND_EDGES, qw44/qw45) decodificada con `tools/decode_send_ir.py`.
Estado de confianza: la codificación está VERIFICADA en el emulador (174/174 pares con L^AA);
las magnitudes de tiempo y frecuencia salen del emulador y deben confirmarse con osciloscopio en el equipo real.

## 1. Capa física
- Señal: línea **RTS0** del Z8S180 (bit 4 del registro CNTLA0, puerto 00h). Se maneja por software (bit-banging);
  no usa el UART (TDR0). Termina en el LED/puerto J1 (según el análisis de hardware: solo transmisión).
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

## 4. Contenido enviado (texto de prueba: carpeta "a"/estudiante "a"/profesor "s", archivo "a", texto "hi")
Datos (L, sin los L^AA), 9E (Send to Computer) y 8E (Send to Printer) idénticos en este tramo:

```
20 20 "Student : a" (espacios hasta col. 48) "File : a" 0D
20 20 "Teacher : s" (espacios hasta col. 48) "Date : Dec. 25, 2041 " 0D
"-------------------------------------------" (43 guiones)
FD ...   (siguiente carácter, cortado al terminar la captura de 34 s)
```
- Cabecera de página: 2 líneas de 56 columnas + línea de guiones. Fecha de ejemplo del RTC emulado ("Dec. 25, 2041").
- CR = 0x0D separa líneas (el firmware inserta además un carácter tras CR por la pila 0134, D044).
- 0xFD tras la línea de guiones: aún no identificado (¿marca de inicio de cuerpo o carácter de formato?). Pendiente decodificar con qw45.
- Totales mostrados en pantalla durante el envío: 700 (9E) y 807 (8E) para el mismo texto → los formatos difieren en longitud;
  la diferencia concreta (cuerpo/códigos de impresora) se documenta tras qw45.

## 5. Notas para el receptor (ATtiny)
- Un receptor IR integrado tipo TSOP (38 kHz) NO detectará 19.2 kHz; usar fotodiodo/fototransistor + filtro/detector
  de envolvente (o contar pulsos: ráfaga = ≥1 pulso en una ventana de ~1.5 periodos) y muestrear a mitad de unidad.
- Algoritmo sugerido: esperar ráfaga → ese es el arranque → muestrear cada 1.677 ms a +0.5, +1.5, ... +8.5 unidades (D0..D7,
  nivel "ráfaga presente" = 0) → comprobar stop (reposo) → emparejar L y L^AA.
- Tolerancia de tiempo: la unidad es ±0.5 % (reloj del emisor), sobra con el oscilador interno del ATtiny recalibrado.
- Polaridad física (LED activo en bajo/alto, qué nivel de RTS0 enciende el LED) no verificada; la lógica anterior
  es sobre el nivel de la señal, no sobre la luz.

## 6. Cómo reproducir la captura
1. Binario writerdiag con `WRITER_SEND_EDGES=<archivo>` (commit 872de83 en adelante).
2. Teclas: carpeta "hi"(…) → archivo → texto "hi" → 9E o 8E (scripts run_qw44.sh / run_qw45.sh en Vontar).
3. `python3 tools/decode_send_ir.py <archivo_flancos>` → tramas, pares válidos, hex de los datos.
