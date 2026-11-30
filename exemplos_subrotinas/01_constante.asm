.data
reservado: 0
.text
_INICIO:
L2_main:
    CALL L1_constante
    STO $out_port
    HLT 0
L1_constante:
    LDI 42
    RETURN
