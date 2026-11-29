.data
v0_i: 0
tmp0: 0
tmp1: 0
.text
_INICIO:
    LDI 5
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
    LDI 99
    STO $out_port
    JMP L1_while
L2_end_while:
    LDI 5
    STO v0_i
L6_for:
    LD v0_i
    STO tmp0
    LDI 3
    STO tmp1
    LD tmp0
    SUBI 0
    BLT L9_left_negative
    LD tmp1
    SUBI 0
    BLT L7_end_for
    JMP L10_same_sign
L9_left_negative:
    LD tmp1
    SUBI 0
    BGE L8_body
L10_same_sign:
    LD tmp0
    SUB tmp1
    BLT L8_body
    JMP L7_end_for
L8_body:
    LDI 99
    STO $out_port
    LD v0_i
    ADDI 1
    STO v0_i
    JMP L6_for
L7_end_for:
L11_do:
    LD v0_i
    STO $out_port
    LD v0_i
    STO tmp0
    LDI 3
    STO tmp1
    LD tmp0
    SUBI 0
    BLT L13_left_negative
    LD tmp1
    SUBI 0
    BLT L12_end_do
    JMP L14_same_sign
L13_left_negative:
    LD tmp1
    SUBI 0
    BGE L11_do
L14_same_sign:
    LD tmp0
    SUB tmp1
    BLT L11_do
    JMP L12_end_do
L12_end_do:
    HLT 0
