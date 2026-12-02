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

## Septima ronda: buscando "Delete File" (qw13 / qw14)

ROM: el manual embebido dice "clear the Journal using the Delete File key" (C0CAF4), es decir hay una tecla dedicada. Cadenas: Delete File C0F74, Delete Folder C12A4 (con WARNING), System Memory C19FC (Free RAM / Free Files), Enter Grade/Class y Enter Password cerca de C1D2A. Direccion logica = 0x3000 + (archivo - 0xC0000).

Tablas de despacho de teclas por pantalla (entradas de 4 bytes: codigo, byte de flags, handler16; terminan en 00 00):
- Lista F1-F8 (C0253): F8/A7 -> 32FE (mismo handler), 1B -> 3302, 9F -> 3231 (menu QuickWrite), CA,C5,D5,E5,EB,E3,D4,C4 = F1..F8.
- Todas las tablas de pantalla ligan F8 y A7 al mismo handler y ESC (1B) a otro: confirmacion estatica de que A7 y F8 son la misma funcion.
- Pantalla de la carpeta (C1D82): F8/A7 -> 4F4A, ESC -> 4F4E, y 'T' (0x54) con flags 04 -> 4D95, que llama a Delete File (3E89). Es el unico llamador de Delete File en la ROM de aplicaciones.
- C18DD: E7, FD, F7, FF (flechas) y 0D (Return): navegacion de lista.
- Y/N: C0FDE y C13xx (59/79/4E/6E).

Pruebas (menu de la carpeta, archivo ">a", tras apagar/encender): teclas 97, 98, 9B, AD, C8 y Return -> sin efecto. T (R5C14) con R6C1 mantenida -> sin efecto. Con R3C7 o R5C9 mantenidas desde el inicio la pantalla queda en blanco tras reencender (el modificador mantenido altera el arranque), asi que no concluyente.

Pendiente: entender la semantica del byte de flags (04) en las tablas, probar T mayuscula (shift solo en esa pulsacion), 'Free Files/System Memory'.

## Octava ronda: mapa completo del menu de carpeta y borrado (qw15) - CONFIRMADO

Tabla de teclas del menu de carpeta (ROM C1E8E, `call 554D` seguido de tabla inline; cada entrada = palabra 16 bit [flags<<8 | codigo] -> handler; flags = (D088 & 0x1C), es decir modificadores bit2=R6C1, bit3=R3C7, bit4=R4C15; las letras con modificador activo llegan en mayuscula):

| Entrada | Accion | Handler/ROM |
|---|---|---|
| F8, A7 | apagar (misma funcion) | 4F4A |
| 1B (ESC) | salir/atras | 4F4E |
| **CB (celda R4C4)** | **Delete File** ("File : x / Are You Sure (Y/N)?") | 3F9C |
| 0D (Return) | abrir archivo seleccionado ("Unable to Edit Selected File" si falla) | 4C56 |
| n / N | Name Your New File | 4630 |
| k / K | Keyboarding (KEYINS) | 3E.. |
| 9F | Edit Quickwrite File ("Select F1 to F8") | 3231 |
| FE | Applications / Utilities | 3BCF |
| R6C1 + D | Delete Folder (WARNING, Y/N) | 4323 |
| R6C1 + F | renombrar carpeta | 40FF |
| R6C1 + N | editar Student Name | 4196 |
| R6C1 + T | editar Teacher Name | 4235 |
| R6C1 + P | Folder Password (Enter / New) | 3D1B |
| R6C1 + I | Set IR Delay | 405F |
| R6C1+R4C15 + C | ajustar hora ("Arrows to Adjust Time, ENTER") | 4807 |
| R6C1+R4C15 + H | Enable Writing Helpers (Y/N) | 447D |
| R6C1+R4C15 + T | Automatic Writing Tips Enabled/Disabled | 45A7 |

Prueba: en la carpeta "hi" con el archivo "a": CB -> pantalla "Delete File / File : a / Are You Sure (Y/N)?"; Y (R5C13) -> el archivo desaparece de la lista del menu (queda solo "hi" y K/N). El bloque 3C5A de FF800 sigue intacto en el volcado inmediato (len 0x42): el borrado actua primero sobre el directorio y no limpia el bloque (se vera si se reutiliza/compacta al siguiente guardado). Confianza: alta en la funcion de CB y en la tabla; media en cuando se libera la SRAM.

## Novena ronda: acordes con R6C1 en el menu de carpeta (qw16) - CONFIRMADOS

Causa del fallo de qw14: snap/qw5.lua pulsa WRITER_MOD en frames fijos 1400-1695 y los rellenos R6C1 (press/release a +12) soltaban el modificador antes de la tecla de prueba. Con snap/qw5b.lua (WRITER_MODT/WRITER_MODE: R6C1 solo de 1495 a 1530, tecla de prueba #22 en ~1510) los acordes funcionan:

| Acorde | Pantalla observada |
|---|---|
| R6C1 + D (R3C10) | "Delete Folder 1? (Y/N)?" |
| R6C1 + P (R0C3) | "Enter New Folder Password / Password : [ ] / Verify : [ ]" (dos entradas: clave y verificacion) |
| R6C1 + F (R3C14) | "Folder 1 / Folder Name : hi / New Folder Name : [ ]"; Return -> encadena "Student Name : a / New Student Name" (edicion de los datos de la carpeta en cadena) |
| R6C1 + T (R5C14) | "Folder 1 / Teacher Name : s / New Teacher Name : [ ]" (solo profesor) |
| R6C1 + I (R0C12) | "Set IR Delay / Current Delay : 0 / New Delay : [ ]" (parametro de software; el equipo no tiene IR, no relevante para el emulador) |

El modificador R6C1 (bit2 de D088) es la tecla de "funcion de carpeta". Pendiente: acordes R6C1+R4C15 (+C hora, +H Writing Helpers, +T Writing Tips), FE (Applications/Utilities, posible via a System Memory), confirmar que Y borra la carpeta y limpia sus bloques, y capacidad.

## Decima ronda: pantalla de lista F1-F8, Utilities, borrado de carpeta, System Memory (qw17/qw18/qw19)

Tabla de teclas de la lista F1-F8 (ROM, `call 554D` en 0x5298/0x531C, palabra [flags<<8|codigo] -> handler):

| Entrada | Accion | Resultado observado |
|---|---|---|
| 00CA,00C5,00D5,00E5,00EB,00E3,00D4,00C4 | F1..F8 | crear/abrir carpeta 1-8 |
| **04CA,04C5,04D5,...** (R6C1 + F1, F2, F3...) | **F9..F16** | "Enter Folder Name / Folder 9": hay 16 carpetas, F9-F16 con R6C1 |
| 009F | Edit Quickwrite File | "Select F1 to F8" |
| **0451 (R6C1 + Q, R0C6)** | **System Memory** | `Free RAM : 194.0K` / `Free Files : 236` (con 1 carpeta y 1 archivo de 2 caracteres) |
| 041B (R6C1 + ESC, R6C6) | prueba de EPROM | "Checking EPROM..." (diagnostico/checksum de ROM) |
| 1443 (R6C1+R4C15 + C) | ajustar hora | sin probar |
| 144B (R6C1+R4C15 + K) | handler 3731 | sin probar |
| 1449 (R6C1+R4C15 + I) | Set Unit Network ID (499B) | no relevante (red/IR inexistente) |

Menu de carpeta, FE: con R6C1 (04FE) abre "Utilities" con `Auto-Thesaurus Editor` y `Writing Checklist Editor` (Return en el primero -> "Auto-Thesaurus Bad Word List / Word List Empty / A = Add"). FE sin modificador (00FE, "Applications") no mostro cambio visible en la prueba.

Borrar carpeta (qw18 N4): R6C1+D -> "Delete Folder 1? (Y/N)?" -> Y -> "WARNING! Deleting folder will erase all files. Are you sure you want to delete folder? (Y/N)?" -> Y -> lista con "F1 Available". Doble confirmacion.

Capacidad: la RAM libre con 1 carpeta y 1 archivo pequeno es 194.0K y hay 236 entradas de archivo libres (todavia sin determinar el limite por archivo ni como varia al escribir texto largo). Siguiente: escribir ~2000 caracteres y ver el descenso de Free RAM; crear varios archivos para ver Free Files.

## Undécima ronda: contraseña de carpeta (qw20) y capacidad

**Contraseña (R6C1+P):** pide "Password" y "Verify" (se muestra `*` por carácter). Tras apagar/encender y abrir F1 aparece "Enter Password [ ]".
- Return sin clave (Q1): vuelve a la lista F1–F8 (rechazado).
- 'a' + Return (Q2): abre el menú de la carpeta (K = Keyboarding / N = New File). La clave funciona.

**Formato en SRAM (User DB, FFE40…):** campos de 17 bytes (16 + NUL):
- FFE40 carpeta `hi`; FFE51 alumno `a`; FFE62 profesor `s`; FFE84 contraseña `A`.
- La contraseña se guarda en MAYÚSCULAS (tecleada 'a' → 0x41), es decir, no distingue mayúsculas. Sin cifrar.
- Solo cambian estos 5 bytes en FFE00–FFFFF respecto al volcado inicial.

**Capacidad (estático, ROM):** no hay límite fijo por archivo; solo avisos de memoria (Free RAM 194.0K, 236 entradas libres).

## Duodécima ronda: dos archivos en una carpeta (qw21)

Secuencia: carpeta `hi` → N, `a`, texto `hi` → ESC (guarda y vuelve al menú) → N, `p`, texto `qq` → apagar/encender → F1.
- ESC (R6C6) dentro del editor guarda y vuelve al menú de la carpeta.
- Tras reiniciar, el menú lista los archivos con cursor `>`: `p` primero (el más reciente) y `a` debajo. Return abre `p` con su texto `qq`.
- SRAM: un bloque 3C5A por archivo, separados 0x200: `a` en FF800 (len 0x42, "EDITOR", nombre en +0x1D, texto en +0x40 = `hi`) y `p` en FF600 (texto `qq`). El siguiente bloque se asigna a una dirección menor.
- Cada cabecera lleva un par de bytes distinto en +0x2E/+0x2F (`63 fc` en `a`, `66 0b` en `p`), posible checksum/identificador (sin decodificar).
- El enlace entre archivos no está en un puntero visible dentro del bloque: el directorio vive en User DB (FFE00).

## Decimotercera ronda: acordes R6C1+R4C15 (qw22, con WRITER_MOD2 en snap/qw5c.lua)

Desde la lista F1–F8, con R6C1 y R4C15 mantenidas:
- **+C (R2C10)** → pantalla de ajuste de hora: "5:29:47 AM  Dec 25, 2041 / Arrows to Adjust Time, ENTER When Done" (el valor es el RTC del emulador, no relevante).
- **+K (R3C12)** → handler 3731 = pantalla de ayuda con el rótulo de teclas: `ESC F1…F8 DEL THS SPL / QCK PAU S2C S2P ON / B N M < > ? SFT / CTL ALT → SPC APP INS DEL <- V ->`. Es una leyenda del teclado (útil como referencia de las etiquetas físicas).
- Scripts en Vontar: run_qw22.sh, snap/qw5c.lua (añade WRITER_MOD2 con la misma ventana MODT/MODE).

## Decimocuarta ronda: R6C1+R4C15+H / +T (qw23, qw24)

- Desde la lista F1–F8 (qw23): sin efecto visible (la lista no cambia).
- Desde el menú de carpeta (qw24, chord como tecla #9 tras crear la carpeta): sin efecto visible en 25 frames (sigue "K = Keyboarding / N = New File").
- Diff de SRAM H vs T: solo cambian bytes de pila y el código de la última tecla (0x48 'H' vs 0x54 'T'); User DB (FFE00) no cambia respecto a la creación de carpeta. No hay ajuste persistente detectado.
- Conclusión provisional: +H (447D, Writing Helpers) y +T (45A7, Writing Tips) no abren pantalla propia en estas condiciones; pueden ser interruptores sin retroalimentación visible o necesitar otro contexto (editor de texto). Sin confirmar. En cambio +C (hora) y +K (leyenda de teclado) sí funcionan desde la lista (ver ronda anterior).

## Decimoquinta ronda: Utilities (qw25, R6C1+FE desde el menú de carpeta)

- R6C1+FE abre "Utilities" con dos opciones: `>Auto-Thesaurus Editor` (cursor `>` por defecto) y `Writing Checklist Editor`.
- Return → "Auto-Thesaurus Bad Word List / Word List Empty / A = Add".
- Las letras C o A en el menú Utilities lo cierran y vuelven al menú de carpeta ("K = Keyboarding / N = New File"); no seleccionan opción.
- Pendiente: llegar a "Writing Checklist Editor" requiere mover el cursor (tecla de flecha abajo, celda aún sin identificar en la matriz) o su propia tecla de acceso.

## Decimosexta ronda: flecha abajo y Writing Checklist Editor (qw26)

- **Tabla de teclas ROM 0x964 (fórmula corregida):** índice = 15 + 16·R − C; cada entrada son 4 bytes: handler16, normal, shifted (handlers: 0DBC letras, 0D9A/0D94 especiales, 0DA4 dígitos/símbolos, 0D8C espacio). (La fórmula previa "62+64R−4C" era el offset en bytes mal escalado.)
- Códigos especiales por celda (extracto): R7C0=FF, R7C1=FE (Applications), R7C2=FD, R7C5=FA, R7C6=F9, R7C7=F8 (apagado), R7C8=F7, R4C4=CB (Delete File), R2C4=0D (Return), R6C6=1B (ESC), R2C8=A7 (apagado).
- **En Utilities (R6C1+FE):** FD (R7C2) = flecha abajo: mueve el cursor `>` a "Writing Checklist Editor"; Return → "Writing Checklist Editor / No Checklists / A = Add". FF, FA, F9 y F7 cierran Utilities y vuelven al menú de carpeta.
- Con esto quedan accesibles ambos editores: Auto-Thesaurus (Return) y Writing Checklist (FD + Return).

## Decimoséptima ronda: "A = Add" en Utilities (qw27)

- **Auto-Thesaurus Editor:** Return → lista de "Bad Words"; `A` → pantalla "Add Bad Word [ ]". Tras escribir `hi` + Return vuelve a la lista con `>hi` y las opciones `A = Add / E = Edit / D = Delete`.
- **Writing Checklist Editor (FD, Return):** `A` → "Title of New Checklist / New : [ ]". Tras `hi` + Return abre una pantalla vacía con cursor (editor de los elementos del checklist).
- **SRAM:** el volcado se tomó sin apagar; solo se ven búferes de edición y la pila (C4xxx–CDxxx), sin bloque persistente nuevo en FF000–FFDFF. Los datos se confirman al apagar (igual que los archivos), así que el formato de la lista de palabras / checklists requiere repetir con apagado y encendido (pendiente).

## Decimoctava ronda: lista de palabras Auto-Thesaurus persistente (qw28)

Secuencia: Utilities → Auto-Thesaurus → A → `hi` → Return → apagar/encender → CA (abre la carpeta normalmente).
- Aparece un bloque nuevo 3C5A en **FF800** con nombre **"AT User List"** (len 0x46 = 0x40 de cabecera + 6; la palabra `hi` queda en +0x40 = FF840, precedida en +0x3E por 4 bytes `91 b6 2a 30`, posible checksum/ID).
- Es el mismo mecanismo que un archivo de texto (cabecera 3C5A, nombre en +0x1D). Como en los archivos, se confirma al apagar.
- El bloque de datos del usuario (FFE00) no cambia; la lista de palabras es independiente de la carpeta.
- **Writing Checklist (CL3):** la prueba con apagado no terminó limpia (la secuencia de apagado coincidió con la pantalla "No Checklists / A = Add"); el bloque de checklists queda sin confirmar.

## Decimonovena ronda: Writing Checklist Editor (qw29)

- Flujo: FE (con R6C1) → FD → Return → `A` → título (`hi`) → Return → pantalla de edición del checklist (texto de elementos) → ESC (R6C6). La lista pasa a mostrar `>hi` con `A = Add / T = Title / D = Delete`.
- En el editor de checklist, R2C8 (A7, apagado) no apagó el equipo: el escenario siguió en "Writing Checklist Editor". No se pudo confirmar el commit al apagar (a diferencia de Auto-Thesaurus, qw28).
- SRAM: al abrir el editor se crea el bloque 3C5A **"Writing Checklists"** en FF800 (cabecera `40 00 3c 5a`, nombre en +0x1D) y el contenido está en FEE00–FF9FF: checklists de fábrica en texto ASCII ("Good Writing Checklist", "Persuasive Essay", "Response to Literature", "Six Trait Writing", "Each Body Paragraph", "My Concluding Paragraph"…, con líneas `___…`). Es decir, el editor trabaja sobre una copia en RAM de los checklists predefinidos.
- El checklist de usuario `hi` no se localizó como cadena `hi\0` en esa región (pendiente: repetir con apagado correcto, p.ej. salir al menú de carpeta y apagar con F8/R7C7).

## Vigésima ronda: salir del Writing Checklist Editor (qw30)

Con el checklist `hi` creado y la lista `>hi / A = Add / T = Title / D = Delete` en pantalla:
- ESC (R6C6) dos o tres veces y luego F8 (R7C7): la pantalla no cambia, el editor no se cierra y no hay apagado ("Powering Down..." no aparece). Las pantallas finales de CL6 y CL7 son iguales a la de qw29.
- Misma conducta que con A7 (R2C8) en qw29: en esta lista, ESC, A7 y el código F8 no hacen nada; en Auto-Thesaurus (qw28) A7 sí apagó.
- Por tanto no se ha podido confirmar el commit del bloque "Writing Checklists" ni localizar el checklist de usuario en SRAM. Pendiente: abrir el checklist con Return sobre `>hi` y probar la salida desde ahí.

## Vigésima primera ronda: salida del Writing Checklist Editor (qw31) — hilo cerrado sin resultado

- Return sobre `>hi` no abre el checklist (la lista sigue igual); ESC (R6C6) y A7 (R2C8), solos o en secuencia, tampoco cierran la lista ni apagan. Las pantallas finales de CL8 y CL9 son idénticas a las de qw29/qw30.
- Resultado: dentro de la lista del Writing Checklist Editor no se encontró en estas pruebas ninguna tecla de salida (probadas: ESC, A7, F8 R7C7, Return). En cambio Auto-Thesaurus sí apaga con A7 (qw28), y el bloque persistente "AT User List" sí quedó en FF800.
- Estado: formato persistente de los checklists de usuario sin confirmar. Lo comprobado es solo la copia en RAM de los checklists de fábrica (FEE00–FF9FF, bloque "Writing Checklists"). Se cierra este hilo; se retomaría con una tecla de salida distinta (p. ej. otras teclas especiales aún sin asignar) o con el depurador.
