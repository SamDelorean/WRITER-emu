# Carpetas y archivos (F1-F8) - 2026-12-01

## Evidencia estatica (cadenas del bloque SHELL, ROM C0000)
Folder Name / New Folder Name, Student Name, Teacher Name, Enter Folder Password, Enter New Folder Password, Enter Teacher Password, Password Protection Override, Delete Student Password, Change Teacher Password, "Delete Folder - Deleting folder will erase all files", Name Your New File, "N = New File", Free Files, System Memory, Delete File, "Not Enough Free Memory to Copy File", "Unable to Create QuickWrite File", "Open Your Work Folder / Folder 1 - Folder 8", Edit Quickwrite File.
EDIT-P (File Copy Utility): "Send File to Folder F1-F16?". EDITOR: "You are about to Delete this File.".
Conclusion (alta confianza en la estructura, sin probar el flujo): F1-F8 son 8 carpetas de trabajo con nombre, alumno/profesor y contrasena; dentro hay archivos con nombre, memoria compartida ("System Memory", "Free Files").

## Experimentos (qw5_S*_20261201_141324, volcados .bin y PNG en Drive writerdiag)
- Tras MEM INIT, F1 (CA) muestra "Enter Folder Name" con campo vacio y la etiqueta "Folder 1". Return con campo vacio (3 veces) no avanza ni cambia la SRAM.
- 9F + F1 crea el archivo QuickWrite: aparece en FF800 un bloque con cabecera 40 00 3C 5A (64 bytes), nombre EDITOR, titulo "QuickWrite F1". La longitud del bloque es 64 con 0, 2 u 8 caracteres escritos: el texto no se confirma en SRAM mientras se edita (o vive fuera de esa pagina).
- Pendiente: nombrar una carpeta con texto (S1, sin captura), salir del editor (A7/F8) y ver si el bloque crece; crear F2..F8; ver "N = New File"/"Name Your New File" y la lista de archivos.
