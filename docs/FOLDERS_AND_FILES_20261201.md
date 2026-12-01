# Carpetas y archivos (F1-F8) - 2026-12-01

## Evidencia estatica (cadenas del bloque SHELL, ROM C0000)
Folder Name / New Folder Name, Student Name, Teacher Name, Enter Folder Password, Enter New Folder Password, Enter Teacher Password, Password Protection Override, Delete Student Password, Change Teacher Password, "Delete Folder - Deleting folder will erase all files", Name Your New File, "N = New File", Free Files, System Memory, Delete File, "Not Enough Free Memory to Copy File", "Unable to Create QuickWrite File", "Open Your Work Folder / Folder 1 - Folder 8", Edit Quickwrite File.
EDIT-P (File Copy Utility): "Send File to Folder F1-F16?". EDITOR: "You are about to Delete this File.".
Conclusion (alta confianza en la estructura, sin probar el flujo): F1-F8 son 8 carpetas de trabajo con nombre, alumno/profesor y contrasena; dentro hay archivos con nombre, memoria compartida ("System Memory", "Free Files").

## Experimentos (qw5_S*_20261201_141324, volcados .bin y PNG en Drive writerdiag)
- Tras MEM INIT, F1 (CA) muestra "Enter Folder Name" con campo vacio y la etiqueta "Folder 1". Return con campo vacio (3 veces) no avanza ni cambia la SRAM.
- 9F + F1 crea el archivo QuickWrite: aparece en FF800 un bloque con cabecera 40 00 3C 5A (64 bytes), nombre EDITOR, titulo "QuickWrite F1". La longitud del bloque es 64 con 0, 2 u 8 caracteres escritos: el texto no se confirma en SRAM mientras se edita (o vive fuera de esa pagina).
- Pendiente: nombrar una carpeta con texto (S1, sin captura), salir del editor (A7/F8) y ver si el bloque crece; crear F2..F8; ver "N = New File"/"Name Your New File" y la lista de archivos.

## Segunda ronda (qw6_A*_20261201_142254, PNG y .bin en Drive writerdiag)
- Crear carpeta: F1 sin inicializar -> "Enter Folder Name" -> escribir nombre (hello) + Return -> "Enter Student Name" (campo vacio; Return vacio no avanza). El nombre aun no esta en SRAM: solo en RAM de trabajo (C5E24); no se crea bloque nuevo hasta completar el flujo. Faltan los pasos siguientes (Student/Teacher, contrasena).
- Archivo QuickWrite: al escribir "hello" y salir con A7 (R2C8) o con F8 (R7C7) el bloque de F1 en FF800 pasa de 64 a 69 bytes (cabecera 40 + 5 caracteres) y el texto queda en FF840. La longitud del bloque es dinamica: 64 + numero de caracteres, y se compromete al salir del editor (no mientras se escribe). A7 y F8 se comportan igual aqui y la pantalla se queda en blanco tras la tecla.
- Esto indica asignacion dinamica por bloques, no 8 particiones fijas. La capacidad maxima por archivo/total sigue sin medirse (probablemente la memoria libre de la SRAM; hay que localizar el limite en el Editor o llenar memoria).

## Tercera ronda: flujo completo de carpeta F1 (qw7 B1/B2)

Flujo observado (F1 = tecla CA): Enter Folder Name -> "hi" + Return -> Enter Student Name -> "a" + Return -> Enter Teacher Name -> "s" + Return -> pantalla de la carpeta "hi" con menu `K = Keyboarding` / `N = New File`. Return/letras extra en ese menu no cambian nada (solo K y N son validas; N no se probo aun).

Persistencia (volcado SRAM, dump B2 vs init): los 3 nombres se guardan en el bloque SHELL "User DB" (FFE00, len 0x600) como campos de 16 bytes consecutivos: nombre carpeta (FFE4E..), alumno, profesor (a partir de FFE40: `hi`, `a`, `s`, separados por 16 bytes). Tambien aparecen copias en RAM de trabajo (C5DF3, C5F86), es decir el buffer de edicion. No aparece bloque 3C5A nuevo: la carpeta aun no tiene archivos.

Confianza: alta en el flujo y el guardado de los 3 campos; media en el formato exacto del registro; sin probar: N (Name Your New File), K, abrir, borrar, password, capacidad.

## Cuarta ronda: N = New File y K = Keyboarding (qw8 C1/C2)

**N (celda R7C13):** pantalla "Name Your New File" con campo `[ ... ]` de ~24 caracteres (mas ancho que los de carpeta, 16). Nombre "a" + Return -> entra directo al EDITOR con el archivo en blanco; "hi" + Return escribe texto normal. En SRAM aparece de inmediato un bloque 3C5A en FF800: len 0x40 (solo cabecera, 0 caracteres), app "EDITOR", nombre del archivo "a" en la cabecera. El texto vive en RAM de trabajo (C604E) hasta salir del editor (A7/F8), cuando el bloque crece a 0x40+caracteres (mecanismo de la ronda 2). Hay que verificar con salida del editor que el archivo quede dentro de la carpeta "hi" y reaparezca en su menu.

**K (celda R3C12):** carga la app KEYINS: pantalla "Keyboard Instructor Ver 1.10" y luego "Assessment 1". En SRAM FF800 pasa a bloque len 0x600 `KEYINS` / "KeyIns DB" (base de datos del tutor, misma talla que "User DB"). Hay fecha ("Dec. 25, 2041") en RAM de trabajo en C6989: valor por defecto del reloj/datos del tutor.

Los nombres de carpeta/alumno/profesor siguen en User DB (FFE40) sin cambio en ambos casos.

Sin probar: salir del editor y reabrir el archivo desde el menu de la carpeta, borrar, password, capacidad maxima.

## Quinta ronda: guardar archivo y salir (qw9 D1/D2)

Las teclas R2C8 (A7) y R7C7 (F8) dan el mismo resultado desde el editor: pantalla "Powering Down..." y luego la lista de carpetas: `F1 hi`, `F2..F6 Available`, `F7`... (las ocupadas muestran el nombre de la carpeta; las libres, "Available").

SRAM tras guardar: bloque 3C5A en FF800 con len 0x42 = 0x40 de cabecera + 2 caracteres. Cabecera: app "EDITOR", nombre del archivo ("a"), texto "hi" en +0x40. Confirma la regla "len = 0x40 + caracteres" para un archivo con nombre dentro de carpeta. El registro de carpeta sigue en User DB (FFE40). No hay referencia visible archivo->carpeta mas alla de la posicion: pendiente comprobar con 2 archivos o 2 carpetas.

Siguiente: reabrir F1 (menu de la carpeta con archivo), borrar, password.

## Sexta ronda: reabrir/borrar (qw10 E1/E2) - sin resultado util

Tras R2C8 el equipo muestra "Powering Down..." y no atiende teclas hasta que aparece la lista F1-F8 (mas de ~4 teclas a 22 frames). Las teclas CA y D enviadas durante ese lapso se ignoraron. Reintento con ~7 teclas de relleno (R6C1) antes de CA. Dato util: la lista F1-F8 aparece sola sin reiniciar tras salir del editor.
