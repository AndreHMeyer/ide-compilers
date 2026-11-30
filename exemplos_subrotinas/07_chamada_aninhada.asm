.data
v1_valor: 0
tmp0: 0
tmp1: 0
const0: 32767
v3_a: 0
v4_b: 0
tmp2: 0
tmp3: 0
tmp4: 0
tmp5: 0
.text
_INICIO:
L3_main:
    LDI 2
    STO tmp4
    LD tmp4
    STO v1_valor
    CALL L1_dobro
    STO tmp4
    LDI 3
    STO tmp5
    LD tmp5
    STO v1_valor
    CALL L1_dobro
    STO tmp5
    LD tmp4
    STO v3_a
    LD tmp5
    STO v4_b
    CALL L2_somar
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
L2_somar:
    LD v3_a
    ADD v4_b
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
