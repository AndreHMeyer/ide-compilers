.data
v1_limite: 0
v2_soma: 0
v3_i: 0
tmp0: 0
tmp1: 0
const0: 32767
tmp2: 0
.text
_INICIO:
L7_main:
    LDI 5
    STO tmp2
    LD tmp2
    STO v1_limite
    CALL L1_somatorio
    STO $out_port
    HLT 0
L1_somatorio:
    LDI 0
    STO v2_soma
    LDI 0
    STO v2_soma
    LDI 0
    STO v3_i
    LDI 0
    STO v3_i
L2_for:
    LD v3_i
    STO tmp0
    LD v1_limite
    STO tmp1
    LD tmp0
    SUBI 0
    BLT L5_left_negative
    LD tmp1
    SUBI 0
    BLT L3_end_for
    JMP L6_same_sign
L5_left_negative:
    LD tmp1
    SUBI 0
    BGE L4_body
L6_same_sign:
    LD tmp0
    SUB tmp1
    BLT L4_body
    JMP L3_end_for
L4_body:
    LD v2_soma
    ADD v3_i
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
    STO v2_soma
    LD v3_i
    ADDI 1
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
    STO v3_i
    JMP L2_for
L3_end_for:
    LD v2_soma
    RETURN
