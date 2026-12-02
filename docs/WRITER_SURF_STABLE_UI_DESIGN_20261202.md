# Writer Emulator "Stable" para Surf — diseño (sin implementar; Surf está sin conexión)

Fecha: 2026-12-02. Base: AS2K Emulator Stable (repo SamDelorean/AS2K-Emulator, carpeta `stable/`: `frontend/as2k_ui.py`
(GTK3), `frontend/as2k_session.py`, `frontend/as2k_pcl_to_pdf.py`, `scripts/install-surface-local.sh`, núcleo MAME reducido).
Decisión del usuario: no se inicia el trabajo hasta que Surf esté en línea. Este documento fija el alcance.

## 1. Qué se reutiliza tal cual de AS2K
- Estructura GTK (ventana, barra de menús, escala 100/200/300 %, pantalla completa), capturas PNG, grabación MP4, gestor de sesión
  (ROM/NVRAM, reset), instalador para Surface RT (`install-surface-local.sh`), contrato núcleo↔UI por archivos:
  `*_UI_CONTROL_FILE` (UI→núcleo, comandos), `*_UI_EVENT_FILE` (núcleo→UI, eventos), `*_UI_FRAME_FILE` (copia del LCD).
- Captura a TXT/PDF: `tools/writer_send_capture.py` (ya hecho en este repo) en lugar de `as2k_pcl_to_pdf.py`.

## 2. Cambios de la UI para Writer
**Pantalla:** LCD HD44780 40×4 (el emulador ya vuelca `WRITER_UI_FRAME_FILE`; confirmar formato/tamaño antes de adaptar el dibujo).
**Teclas virtuales (decisión del usuario 2026-12-02): las funciones especiales que no tienen tecla propia en el teclado.** Dos filas:
| Fila | Botones (celda / código) |
|---|---|
| 1 | **F1…F8** (R4C5 CA, R4C10 C5, R5C10 D5, R6C10 E5, R6C4 EB, R6C12 E3, R5C11 D4, R4C11 C4; fuente KEYBOARD_FKEYS_20261201.md) |
| 2 | **Send→Computer** (R1C1, 9E), **Send→Printer** (R0C1, 8E), **Spell Check** (R1C2, 9D), **Thesaurus** (R1C4, 9B), **Score** (R4C0, CF), **Premium Apps** (R7C1, FE) |
Fuera de los botones (existen como teclas y se usan con el teclado del anfitrión): letras, dígitos, flechas, Home/End, PgUp/PgDn, Del, Enter, Shift/Caps/Ctrl/Alt. Power queda en el menú Máquina.
Teclado del anfitrión → matriz Writer con la tabla completa (letras/dígitos ya mapeados por celda).

**Principio (decisión del usuario 2026-12-02): visualización y menús lo más parecidos posible a AS2K.** Se conserva el código de `as2k_ui.py` y solo cambia lo que no aplica a Writer:
- Misma ventana: cabecera de identidad con estado PC / IR / impresora, marco hundido con el LCD en la misma paleta de dos colores y la misma escala (100/200/300 %, pantalla completa), línea de actividad IR (últimos 64 bytes en hex y total), las dos filas de botones debajo, misma barra de menús en modo normal y pantalla completa, mismos diálogos, textos en español.
- Mismo orden y etiquetas de menús:
  - **Archivo**: Abrir ROM…, Captura de pantalla… (PNG), Iniciar grabación / Detener y guardar… (MP4 sin audio), Salir. (Se omiten Abrir DictROM y Bootstrap/payload: no existen en Writer.)
  - **Máquina**: Reiniciar Writer (en lugar de "Reiniciar AlphaSmart"), **Master Reset…** (nuevo, §3), separador, PC conectado, Impresora conectada, Infrarrojo activo (casillas, igual que AS2K).
  - **Ver**: 100 %, 200 %, 300 %, Pantalla completa.
  - **Configuración**: Mostrar rutas de trabajo.
  - **Ayuda**: Atajos de teclado…, Acerca de Writer Emulator.
- Comportamiento de salida idéntico: PC conectado → al cerrar la sesión se ofrece guardar el texto como .txt; Impresora conectada → al completar el trabajo se ofrece "Guardar como PDF"; IR → actividad en la línea de estado.
- Diferencias inevitables: tamaño/proporción del LCD (HD44780 40×4 en lugar de 240×36; confirmar formato del volcado antes de adaptar el dibujo) y la rotulación de los botones.

## 3. Menú Master Reset con contraseña superpuesta
- Función: Máquina → **Master Reset…** muestra la contraseña **ACE135** (confirmada por captura real, docs/ACE135_REAL_PASSWORD_ENTRY_CONFIRMED_20261128.md) para que el usuario la teclee.
- Procedimiento real del firmware (corregido: docs/KEYBOARD_FKEYS_20261201.md): chord **ESC + Z (R6C6 + R2C6)** al arrancar → pantalla "Enter Master Reset Password" → teclear A C E 1 3 5 → Enter (R2C4, código 0D). El nombre "F1+F2" quedó retirado.
- **Superposición:** texto "Password: ACE135" dibujado por la UI **sobre una esquina de la ventana, fuera de las 4 líneas del LCD** (p. ej. en el margen inferior derecho del marco, con fondo semitransparente) mediante Gtk.Overlay, no escrito en el búfer del LCD; así nunca tapa la zona que hay que leer ni altera la captura de pantalla (opción de ocultarlo en capturas).
- Se muestra al elegir el menú y se oculta solo al salir de la pantalla de Master Reset o con el menú otra vez. Opción futura: "escribir contraseña automáticamente" (inyección de las 6 teclas); el menú también puede aplicar el chord ESC+Z por el usuario.
- Advertencia en el menú: Master Reset borra la memoria del equipo emulado (SRAM); pedir confirmación.

## 4. Lo que requiere compilar en el núcleo (WRITER, después de la autorización)
1. Lector de archivo de control (`WRITER_UI_CONTROL_FILE`): comandos `KEY <celda|nombre> down/up`, `RESET`, `MASTER_RESET`, `POWER` → matriz de teclado (hoy solo se inyectan teclas con `WRITER_KEYS` por entorno).
2. Archivo de eventos (`WRITER_UI_EVENT_FILE`): `SEND_DONE <ruta .bin>` (usando el decodificador interno de RTS0 en lugar de volcar todos los flancos), `LCD_TEXT` opcional para detectar la pantalla de Master Reset.
3. Decodificador de pares L/L^AA dentro del núcleo (o seguir con `WRITER_SEND_EDGES` + script).
Sin estos tres puntos la UI funcionaría solo en modo lectura de pantalla.

## 5. Plan por fases (cuando Surf esté en línea)
1. Instalar base AS2K Stable en Surf (verificar que arranca) — sin tocar el núcleo.
2. Adaptar la UI (menús, filas de teclas, overlay Master Reset) y probarla con el volcado de LCD de Writer.
3. Compilar el núcleo con control/eventos (pidiendo autorización) y conectar.
4. Pruebas: teclas, Send→TXT, Print→PDF, Master Reset con overlay.
