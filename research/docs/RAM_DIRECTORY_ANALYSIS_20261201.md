# Analisis de volcados de SRAM (2026-12-01)
Volcados fisicos C0000-FFFFF (256 KiB): ramdump_init_20261201_135042.bin (tras MEM INIT) y ramdump_aa_20261201_135042.bin (tras 9F, F1 y "aa"). Drive writerdiag. Script: run_ramdump.sh.

## Confirmado
- Las aplicaciones SI se copian a RAM: en init, el codigo de SHELL (ROM C0000 + 0x40) esta en RAM fisica C3040 (11268 bytes identicos); en aa, el codigo de EDITOR (ROM C2E00 + 0x40) esta en el mismo C3040 (10619 bytes). Cada app ocupa la ventana logica 3000 y sustituye a la anterior.
- Casi toda la SRAM esta a cero salvo RAM de trabajo (C0000-C6FFF, CC000-CEFFF) y la pagina FF000-FFFFF.
- Tabla de directorios con nombres: "System Data", "TXTDIR", "System Exec", "BINDIR", "FIELD" (C6488-C6540 y copia en FFB40-FFBE0), y un bloque SHELL "User DB" en FFE00 con cabecera 00 06 3C 5A.

## Archivo F1
- Tras init, F1 no existe (F1 Available). Tras crear F1 y escribir "aa" aparece en FF800 un bloque con cabecera 40 00 3C 5A, nombre interno "EDITOR" y titulo "QuickWrite F1".
- Los archivos usan el mismo formato de bloque (longitud 16 bits + 3C5A) que las aplicaciones.

## Sin confirmar
- Capacidad en caracteres de F1..F8: no se ve un limite fijo. Hipotesis: bloques asignados desde el final de la SRAM y de tamano variable, no particiones fijas como el AlphaSmart original. Falta crear F1 con 0, 2 y 8+ caracteres para ver si la longitud (0x40 con "aa") cambia, y crear F2..F8 para ver donde se asignan.
- Donde se guarda el texto "aa" dentro del bloque no esta localizado (los bytes cambiados fuera de la cabecera no lo muestran).
