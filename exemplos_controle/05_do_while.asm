.data
v0_i: 0
tmp0: 0
tmp1: 0
.text
_INICIO:
    LDI 0
    STO v0_i
L1_do:
    LD v0_i
    STO $out_port
    LD v0_i
    ADDI 1
    STO v0_i
    LD v0_i
    STO tmp0
    LDI 3
    STO tmp1
    LD tmp0
    SUBI 0
    BLT L3_left_negative
    LD tmp1
    SUBI 0
    BLT L2_end_do
    JMP L4_same_sign
L3_left_negative:
    LD tmp1
    SUBI 0
    BGE L1_do
L4_same_sign:
    LD tmp0
    SUB tmp1
    BLT L1_do
    JMP L2_end_do
L2_end_do:
L5_do:
    LD v0_i
    ADDI 1
    STO v0_i
    LDI 0
    SUBI 0
    BNE L5_do
    JMP L6_end_do
L6_end_do:
    LD v0_i
    STO $out_port
    HLT 0
