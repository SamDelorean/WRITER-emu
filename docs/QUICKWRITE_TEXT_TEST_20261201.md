# Prueba de texto en Quickwrite (2026-12-01)
Secuencia (WRITER_ROM_A19_XOR_A18=1, mapa real, 34 s emulados): contrasena ACE135+ENTER -> 9F (Edit Quickwrite) -> F1 (CA) -> h e l l o espacio w o -> Delete.
Resultado: el texto aparece letra a letra en la pantalla, espacio y Delete (R5C4) funcionan ("hello wo" -> "hello w").
Captura: story_quickwrite_con_xor_20261201_092850_collage.png (Drive writerdiag).
Scripts en Vontar: snap/quickwrite.lua y run_quickwrite.sh (derivados de story.lua / run_story.sh).
Celdas usadas: H=R6C13 E=R0C10 L=R3C11 O=R0C11 W=R0C5 espacio=R7C4 Delete=R5C4.
No probado aun: mayusculas (Shift), Return, navegacion, guardar/abrir archivos, Premium Apps.
