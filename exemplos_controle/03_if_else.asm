.data
v0_numero: 0
tmp0: 0
tmp1: 0
.text
_INICIO:
    LD $in_port
    STO v0_numero
    LD v0_numero
    STO tmp0
    LDI 10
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
    BGE L1_if
    JMP L3_else
L1_if:
    LDI 1
    STO $out_port
    JMP L2_end_if
L3_else:
    LDI 0
    STO $out_port
L2_end_if:
    HLT 0
