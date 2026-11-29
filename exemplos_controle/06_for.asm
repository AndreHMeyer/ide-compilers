.data
v0_soma: 0
v1_i: 0
tmp0: 0
tmp1: 0
.text
_INICIO:
    LDI 0
    STO v0_soma
    LDI 1
    STO v1_i
L1_for:
    LD v1_i
    STO tmp0
    LDI 5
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
    BLE L3_body
    JMP L2_end_for
L3_body:
    LD v0_soma
    ADD v1_i
    STO v0_soma
    LD v1_i
    ADDI 1
    STO v1_i
    JMP L1_for
L2_end_for:
    LD v0_soma
    STO $out_port
    HLT 0
