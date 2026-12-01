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
