# Teclas F y Master Reset (corrección 2026-12-01)

- Master Reset = **ESC + Z** (R6C6 + R2C6). El nombre "F1+F2" está retirado.
- Pantalla "F1 Available ... F8 Available" (bloque SHELL, archivo C0000, base lógica 3000): tabla de despacho en 0x531F.
  - F1..F8 = códigos CA, C5, D5, E5, EB, E3, D4, C4 (manejadores 5387..53A3); variantes con modificador 04CA..04C4. El orden F1..F8 sigue la tabla; la leyenda física falta por confirmar.
  - 0xFE abre Premium Apps; 0xF8 y 0xA7 salen; 0x9F llama a 3231.
- Las etiquetas de `writer.cpp` se actualizaron (se conserva la subcadena "codigo especial 0xNN").
