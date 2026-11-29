.data
v0_a: 0
v1_valido: 0
tmp0: 0
tmp1: 0
.text
_INICIO:
    LDI 5
    STO v0_a
    LD v0_a
    STO tmp0
    LDI 0
    STO tmp1
    LD tmp0
    SUBI 0
    BLT L5_left_negative
    LD tmp1
    SUBI 0
    BLT L4_logic
    JMP L6_same_sign
L5_left_negative:
    LD tmp1
    SUBI 0
    BGE L2_false
L6_same_sign:
    LD tmp0
    SUB tmp1
    BGT L4_logic
    JMP L2_false
L4_logic:
    LD v0_a
    STO tmp0
    LDI 10
    STO tmp1
    LD tmp0
    SUBI 0
    BLT L7_left_negative
    LD tmp1
    SUBI 0
    BLT L2_false
    JMP L8_same_sign
L7_left_negative:
    LD tmp1
    SUBI 0
    BGE L1_true
L8_same_sign:
    LD tmp0
    SUB tmp1
    BLT L1_true
    JMP L2_false
L1_true:
    LDI 1
    JMP L3_bool_end
L2_false:
    LDI 0
L3_bool_end:
    STO v1_valido
    LD v1_valido
    SUBI 0
    BNE L12_logic
    JMP L11_else
L12_logic:
    LD v0_a
    STO tmp0
    LDI 3
    STO tmp1
    LD tmp0
    SUB tmp1
    BEQ L11_else
    JMP L9_if
L9_if:
    LDI 1
    STO $out_port
    JMP L10_end_if
L11_else:
    LDI 0
    STO $out_port
L10_end_if:
    LDI 0
    SUBI 0
    BNE L13_true
    JMP L16_logic
L16_logic:
    LD v1_valido
    SUBI 0
    BNE L13_true
    JMP L14_false
L13_true:
    LDI 1
    JMP L15_bool_end
L14_false:
    LDI 0
L15_bool_end:
    STO $out_port
    HLT 0
