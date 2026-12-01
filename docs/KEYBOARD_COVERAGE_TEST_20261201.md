# Cobertura de teclado en Quickwrite (2026-12-01)
46 teclas con caracter, en lotes de 8, sin Shift y con Shift (modificador R5C9, bit1). Montaje: qw2_20261201_123156_montage.png (Drive writerdiag). Scripts en Vontar: snap/qw2.lua, run_qw2.sh.
Resultado sin Shift: los 6 lotes coinciden con lo esperado (p w q e o i u r / 0 2 1 3 9 8 7 4 / x z c , m v ; \ / s a d l k j f - / ` = 6 5 [ ] y t / ' h g / n b). El "\" se ve como yen en la ROM de caracteres (glifo del KS0066).
Resultado con Shift: letras en mayuscula, digitos como ) @ ! # ( * & $, y " H G ? N B, y S A D L K J F _ coinciden. En los lotes b2 y b4 la resolucion del montaje no permite confirmar los simbolos < : | y ~ + ^ % { } ; las llaves y la tilde pueden no existir en la ROM de caracteres.
No cubierto: Return, Tab, Caps, modificadores bit0/2/3/4, teclas especiales, '.' (no aparece en la tabla).
