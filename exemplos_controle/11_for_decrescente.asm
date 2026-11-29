.data
v0_i: 0
tmp0: 0
tmp1: 0
.text
_INICIO:
    LDI 3
    STO v0_i
L1_for:
    LD v0_i
    STO tmp0
    LDI 0
    STO tmp1
    LD tmp0
    SUBI 0
    BLT L4_left_negative
    LD tmp1
    SUBI 0
    BLT L3_body
    JMP L5_same_sign
L4_left_negative:
    LD tmp1
    SUBI 0
    BGE L2_end_for
L5_same_sign:
    LD tmp0
    SUB tmp1
    BGT L3_body
    JMP L2_end_for
L3_body:
    LD v0_i
    STO $out_port
    LD v0_i
    SUBI 1
    STO v0_i
    JMP L1_for
L2_end_for:
    HLT 0
