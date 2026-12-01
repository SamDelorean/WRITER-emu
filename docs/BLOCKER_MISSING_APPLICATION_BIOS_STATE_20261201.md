# Bloqueo actual: "Missing Application BIOS, 0x203B" — estado al 2026-12-01

Resumen para continuar la búsqueda de la aplicación BIOS/SHELL dentro de la ROM.
Rama `main` (commit base 8ae5d0b). Firmware v3.70, md5 `65b8e6163f50352db4a2f3bcafe02729`.

## 1. Qué se ve en pantalla

Con el mapa real de memoria y la SRAM precargada tras un Master Reset, el LCD muestra:

```
        Aborting App - Fatal Error
Missing Application
BIOS,0x203B
```

Captura: Drive, carpeta `writerdiag`, archivo `lcd_image_20261201_003505.png` (id 1nSA1WliAcUGPkiLf2ynyDwos-avTqi5K). Estado final de CPU: PC=0E27, SP=CFEE, D000=916A, D002=5A3C.
La SRAM fría (sin imagen) se queda en el aviso de memoria (D000=0000, SP=CFFA).

## 2. Por qué ocurre (ya documentado el 2026-11-25)

Ver `APPLICATION_BIOS_STORAGE_SCAN_20261125.md`. Resumen:
- La rutina `0x20FF` (llamada desde `0x2560` tras el Master Reset) busca la aplicación `SHELL` (texto en ROM `0x20E8`; `BIOS\0` en `0x20E3`).
- Usa la tabla de directorios en RAM `D0BB`; el índice `0x12` queda vacío (`D0DF=0000`).
- Sin descriptor, la rutina `0x2015` imprime el mensaje y llama al manejador fatal `0x1FF7` desde `0x203B`. Por eso `0x203B` es una dirección de código, no un ID.
- Los descriptores se crean al escanear bloques (rutina `0x2206`): lee CBR, calcula una ventana con `0x1064`, escribe el CBR nuevo (registro `0x38`) y comprueba una cabecera: `[longitud 16 bits][3C 5A][flags]`. Los bits 0–2 de los flags habilitan los índices `0x11`, `0x12` y `0x13` (`0x21CD`, `0x21E0`, `0x21F3`).

## 3. Hechos nuevos de hoy

1. **Mapa de memoria medido** (ver `U21_74139_PIN_MAP` r2 en Drive): ROM 00000–BFFFF, SRAM 256 KiB en C0000–FFFFF. El análisis del 25-nov suponía la SRAM en 40000–7FFFF; eso NO coincide con las mediciones. El arranque del firmware (23EC) copia ROM 0000–2FFF a C0000 con LDIR y se ejecuta desde ahí, lo que confirma RAM en C0000+.
2. **La primera ventana que escanea el firmware cae en físico 0x40000** (CBR=0x31, `(0x31<<12)+0xF000`). Con el mapa medido eso es ROM, donde hay `37 22 FF 00`, no `3C 5A`: el escaneo falla en la primera cabecera.
3. **La ROM sí contiene bloques con firma `3C 5A`** (búsqueda en todo el archivo, 21 apariciones). 20 están en el último cuarto, C0000–E0800, y solo hay un acierto falso en `02550` (código):

| Offset ROM | Longitud | Siguientes bytes |
|---|---|---|
| C0000 | 2C44 | 442C 3C5A FFFF 0200 |
| C2E00 | 29BB | BB29 3C5A FFFF 0200 |
| C5800 | 0FB6 | B60F 3C5A FFFF 0100 |
| C6800 | 261C | 1C26 3C5A FFFF 0200 |
| C9000 | 15E3 | E315 3C5A FFFF 0400 |
| CA600 | 0AA6 | A60A 3C5A FFFF 0400 |
| CB200 | 1800 | 0018 3C5A FFFF 0200 |
| CCA00 | 15D1 | D115 3C5A FFFF 0200 |
| CE000 | 13ED | ED13 3C5A FFFF 0200 |
| CF400 | 2813 | 1328 3C5A FFFF 0400 |
| D1E00 | 1A28 | 281A 3C5A FFFF 0210 |
| D3A00 | 03F3 | F303 3C5A FFFF 0210 |
| D3E00 | 0A28 | 280A 3C5A FFFF 0100 |
| D4A00 | 183A | 3A18 3C5A FFFF 0210 |
| D6400 | 85E4 | E485 3C5A FFFF 0100 |
| D6440 | 85A4 | A485 3C5A FFFF 0500 |
| DEA00 | 0B8F | 8F0B 3C5A FFFF 0100 |
| DF600 | 0662 | 6206 3C5A FFFF 0100 |
| DFE00 | 0883 | 8308 3C5A FFFF 0100 |
| E0800 | 23A4 | A423 3C5A FFFF 0100 |

   Además aparece el texto `SHELL` en `C0014` (y en `20E8`, el usado por la búsqueda). El bloque en C0000 tiene la forma de una aplicación almacenada (nombre `SHELL` en su cabecera).
4. Esos bloques están justo donde el mapa medido pone la SRAM, que el Z180 NO puede leer como ROM. Esto sugiere que son una imagen de lo que debería haber en SRAM, no ROM ejecutable directa.

## 4. Pistas abiertas (no demostradas)

- **P1 (más prometedora):** `CBR=0x31` frente a `0xB1` difiere solo en el bit 7 y movería la ventana de 0x40000 a 0xC0000, donde están los bloques con `3C 5A`. Revisar cómo calculan `0x2206` y `0x1064` el CBR (¿lee el CBR actual y suma?) y si el emulador (instrucción o núcleo Z180) pierde ese bit. Capturar registros a la entrada de `0x1064`.
- **P2:** el firmware real quizá instala las aplicaciones desde otra fuente (descarga por J1/IR; ver `analisis_download` en Vontar) y "Missing Application BIOS" es el estado normal tras un Master Reset hasta cargarla. No hay evidencia a favor ni en contra.
- **P3:** hay algún mecanismo que copia los bloques de la ROM alta a la SRAM. No se ha encontrado ninguna rutina que lo haga (buscar LDIR/LDDR con origen en ventanas distintas de 0000–2FFF).

## 5. Dónde buscar (Vontar, `/mnt/sd/projects/WRITER_INSTRUCTOR`)

- ROM: `roms/akwriter/akt_writer_v3.70_m27c801.bin`.
- Ghidra: `willem/ghidra_writer/` (proyectos `proj_keyboard_final_20261126`, `analysis_j1_20261126/project_final`, `project_bank13`, `project_queue`).
- Imagen de SRAM tras Master Reset: `snap/mr_real_20261201_001833.bin` (256 KiB, base física C0000).
- Scripts: `run_realmemmap_masterreset.sh`, `run_sram_persist_test.sh`, `run_lcd_capture.sh`.

## 6. Cómo reproducir

```
WRITER_REAL_MEMMAP=1 WRITER_SRAM_IMAGE=snap/mr_real_20261201_001833.bin \
  WRITER_UI_FRAME_FILE=/ruta/frame.ppm \
  ./writerdiag akwriter -rompath roms -video none -sound none -nothrottle \
  -seconds_to_run 32 -log -skip_gameinfo
```
Para repetir el Master Reset: añadir `WRITER_TEST_MASTER_RESET_KEYS=1 WRITER_TEST_BYPASS_PASSWORD_TO_RESET=1` y volcar la SRAM con `WRITER_MEM_DUMP_FILE=... WRITER_MEM_DUMP_BASE=c0000 WRITER_MEM_DUMP_LEN=40000`.
