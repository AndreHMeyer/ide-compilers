.data
v1_valor: 0
tmp0: 0
tmp1: 0
const0: 32767
v3_resultado: 0
tmp2: 0
tmp3: 0
.text
_INICIO:
L2_main:
    LDI 10
    STO tmp2
    LD tmp2
    STO v1_valor
    CALL L1_dobro
    STO tmp2
    LDI 5
    STO tmp3
    LD tmp3
    STO v1_valor
    CALL L1_dobro
    STO tmp3
    LD tmp2
    ADD tmp3
    STO tmp2
    AND const0
    STO tmp3
    LD tmp2
    SRL 15
    ANDI 1
    SLL 15
    STO tmp2
    LD tmp3
    SUB tmp2
    STO v3_resultado
    LD v3_resultado
    STO $out_port
    HLT 0
L1_dobro:
    LD v1_valor
    ADD v1_valor
    STO tmp0
    AND const0
    STO tmp1
    LD tmp0
    SRL 15
    ANDI 1
    SLL 15
    STO tmp0
    LD tmp1
    SUB tmp0
    RETURN
