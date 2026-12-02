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
**Dos filas de teclas virtuales (con las posiciones físicas ya cerradas en KEYBOARD_PHYSICAL_MAP_20261202.md):**
| Fila | Teclas |
|---|---|
| 1 (funciones) | Send→Computer (R1C1, código 9E), Send→Printer (R0C1, 8E), Spell Check (R1C2, 9D), Thesaurus (R1C4, 9B), Score (R4C0, CF), Power (R2C8, A7) y las F1…F8 de carpetas/archivos según se confirmen |
| 2 (edición) | ←, ↑, ↓, → (R7C8, E7, R7C2, R7C0), Home (R4C8), End (R1C8), PgUp (R4C7), PgDn (R1C7), Del (R4C2), Enter (R2C4) |
| Modificadores (pulsables/sticky) | Shift (R2C9), Caps (R5C5, conmuta), Ctrl (R3C7), Alt (R6C1) |
Teclado del anfitrión → matriz Writer con la tabla completa (letras/dígitos ya mapeados por celda).

**Menús adaptados (solo funciones conocidas):**
- Archivo: Abrir ROM, Captura de pantalla (PNG), Grabación (MP4), Salir.
- Máquina: Reiniciar, **Master Reset…**, Apagar (tecla Power).
- Salida: PC conectado (→ guarda TXT al terminar el envío 9E), Impresora (→ PDF al terminar 8E), actividad IR (últimos 64 bytes y total; opcional).
- Ver: escalas, pantalla completa. Configuración: rutas de trabajo. Ayuda: atajos, acerca de "Writer Emulator".
(No se copian los menús de bootstrap/DictROM/payload de AS2K: no aplican a Writer.)

## 3. Menú Master Reset con contraseña superpuesta
- Función: Máquina → **Master Reset…** muestra la contraseña **ACE135** (confirmada por captura real, docs/ACE135_REAL_PASSWORD_ENTRY_CONFIRMED_20261128.md) para que el usuario la teclee.
- Procedimiento real del firmware: chord **F1+F2** al arrancar → pantalla "Enter Master Reset Password" → teclear A C E 1 3 5 → Enter (R2C4, código 0D).
- **Superposición:** texto "Password: ACE135" dibujado por la UI **sobre una esquina de la ventana, fuera de las 4 líneas del LCD** (p. ej. en el margen inferior derecho del marco, con fondo semitransparente) mediante Gtk.Overlay, no escrito en el búfer del LCD; así nunca tapa la zona que hay que leer ni altera la captura de pantalla (opción de ocultarlo en capturas).
- Se muestra al elegir el menú y se oculta solo al salir de la pantalla de Master Reset o con el menú otra vez. Opción futura: "escribir contraseña automáticamente" (inyección de las 6 teclas).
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
