.data
v0_i: 0
tmp0: 0
tmp1: 0
.text
_INICIO:
    LDI 0
    STO v0_i
L1_while:
    LD v0_i
    STO tmp0
    LDI 3
    STO tmp1
    LD tmp0
    SUBI 0
    BLT L4_left_negative
    LD tmp1
    SUBI 0
    BLT L2_end_while
    JMP L5_same_sign
L4_left_negative:
    LD tmp1
    SUBI 0
    BGE L3_body
L5_same_sign:
    LD tmp0
    SUB tmp1
    BLT L3_body
    JMP L2_end_while
L3_body:
    LD v0_i
    STO $out_port
    LD v0_i
    ADDI 1
    STO v0_i
    JMP L1_while
L2_end_while:
    LD v0_i
    STO $out_port
    HLT 0
