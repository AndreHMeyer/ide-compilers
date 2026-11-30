.data
v1_valor: 0
tmp0: 0
tmp1: 0
const0: 32767
v3_valor: 0
tmp2: 0
tmp3: 0
tmp4: 0
.text
_INICIO:
L3_main:
    LDI 10
    STO tmp4
    LD tmp4
    STO v3_valor
    CALL L2_calcular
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
L2_calcular:
    LD v3_valor
    STO tmp2
    LD tmp2
    STO v1_valor
    CALL L1_dobro
    ADDI 5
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
    RETURN
