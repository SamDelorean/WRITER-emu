# Estado del teclado (2026-12-01)
Funcionalmente cerrado: las 128 posiciones de la matriz ya producen en el emulador el codigo que decodifica la ROM (tabla 0x0964); las 30 celdas con handler 0D68 no generan nada.
Pendiente solo cosmetico: leyenda impresa de 18 teclas especiales (columnas C0,C1,C2,C7,C8 en filas R0,R1,R2,R4,R6,R7) y del modificador bit 3. Se completa con fotos del teclado fisico; mientras tanto se identifican por su codigo especial.
Patron deducido (hipotesis, sin confirmar): los codigos bajan por columna dentro de cada fila (R7: FF,FE,FD en C0-C2; F8,F7 en C7-C8; R1: 9F..9D y 98,97; R4: CF,CD y C8,C7), lo que sugiere grupos de teclas laterales de funcion/archivo.
