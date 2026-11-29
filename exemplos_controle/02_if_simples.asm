.data
v0_a: 0
tmp0: 0
tmp1: 0
.text
_INICIO:
    LDI 5
    STO v0_a
    LD v0_a
    STO tmp0
    LDI 3
    STO tmp1
    LD tmp0
    SUBI 0
    BLT L4_left_negative
    LD tmp1
    SUBI 0
    BLT L1_if
    JMP L5_same_sign
L4_left_negative:
    LD tmp1
    SUBI 0
    BGE L3_else
L5_same_sign:
    LD tmp0
    SUB tmp1
    BGT L1_if
    JMP L3_else
L1_if:
    LDI 10
    STO $out_port
L3_else:
    LD v0_a
    STO tmp0
    LDI 3
    STO tmp1
    LD tmp0
    SUBI 0
    BLT L9_left_negative
    LD tmp1
    SUBI 0
    BLT L8_else
    JMP L10_same_sign
L9_left_negative:
    LD tmp1
    SUBI 0
    BGE L6_if
L10_same_sign:
    LD tmp0
    SUB tmp1
    BLT L6_if
    JMP L8_else
L6_if:
    LDI 99
    STO $out_port
L8_else:
    LDI 20
    STO $out_port
    HLT 0
