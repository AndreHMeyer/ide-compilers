.data
v1_a: 0
v2_b: 0
tmp0: 0
tmp1: 0
tmp2: 0
tmp3: 0
.text
_INICIO:
L7_main:
    LDI 10
    STO tmp2
    LDI 20
    STO tmp3
    LD tmp2
    STO v1_a
    LD tmp3
    STO v2_b
    CALL L1_maior
    STO $out_port
    HLT 0
L1_maior:
    LD v1_a
    STO tmp0
    LD v2_b
    STO tmp1
    LD tmp0
    SUBI 0
    BLT L5_left_negative
    LD tmp1
    SUBI 0
    BLT L2_if
    JMP L6_same_sign
L5_left_negative:
    LD tmp1
    SUBI 0
    BGE L4_else
L6_same_sign:
    LD tmp0
    SUB tmp1
    BGT L2_if
    JMP L4_else
L2_if:
    LD v1_a
    RETURN
    JMP L3_end_if
L4_else:
    LD v2_b
    RETURN
L3_end_if:
    RETURN
