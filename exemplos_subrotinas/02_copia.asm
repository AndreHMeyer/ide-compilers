.data
v1_numero: 0
v3_valor: 0
v4_resultado: 0
tmp0: 0
.text
_INICIO:
L2_main:
    LDI 10
    STO v3_valor
    LD v3_valor
    STO tmp0
    LD tmp0
    STO v1_numero
    CALL L1_alterar
    STO v4_resultado
    LD v3_valor
    STO $out_port
    LD v4_resultado
    STO $out_port
    HLT 0
L1_alterar:
    LDI 100
    STO v1_numero
    LD v1_numero
    RETURN
