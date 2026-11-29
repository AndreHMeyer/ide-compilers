.data
v0_v: 0, 0, 0, 0
v1_i: 0
tmp0: 0
tmp1: 0
v2_j: 0
.text
_INICIO:
    LDI 0
    STO v1_i
L1_for:
    LD v1_i
    STO tmp0
    LDI 4
    STO tmp1
    LD tmp0
    SUBI 0
    BLT L4_left_negative
    LD tmp1
    SUBI 0
    BLT L2_end_for
    JMP L5_same_sign
L4_left_negative:
    LD tmp1
    SUBI 0
    BGE L3_body
L5_same_sign:
    LD tmp0
    SUB tmp1
    BLT L3_body
    JMP L2_end_for
L3_body:
    LD v1_i
    STO tmp0
    LD v1_i
    ADDI 10
    STO tmp1
    LD tmp0
    STO $indr
    LD tmp1
    STOV v0_v
    LD v1_i
    ADDI 1
    STO v1_i
    JMP L1_for
L2_end_for:
    LDI 0
    STO v2_j
L6_while:
    LD v2_j
    STO tmp0
    LDI 4
    STO tmp1
    LD tmp0
    SUBI 0
    BLT L9_left_negative
    LD tmp1
    SUBI 0
    BLT L7_end_while
    JMP L10_same_sign
L9_left_negative:
    LD tmp1
    SUBI 0
    BGE L8_body
L10_same_sign:
    LD tmp0
    SUB tmp1
    BLT L8_body
    JMP L7_end_while
L8_body:
    LD v2_j
    STO $indr
    LDV v0_v
    STO tmp0
    LDI 12
    STO tmp1
    LD tmp0
    SUBI 0
    BLT L14_left_negative
    LD tmp1
    SUBI 0
    BLT L11_if
    JMP L15_same_sign
L14_left_negative:
    LD tmp1
    SUBI 0
    BGE L13_else
L15_same_sign:
    LD tmp0
    SUB tmp1
    BGE L11_if
    JMP L13_else
L11_if:
    LD v2_j
    STO $indr
    LDV v0_v
    STO $out_port
L13_else:
    LD v2_j
    ADDI 1
    STO v2_j
    JMP L6_while
L7_end_while:
    HLT 0
