.data
v1_numero: 0
tmp0: 0
.text
_INICIO:
L2_main:
    LDI 10
    STO tmp0
    LD tmp0
    STO v1_numero
    CALL L1_mostrar
    HLT 0
L1_mostrar:
    LD v1_numero
    STO $out_port
    RETURN
