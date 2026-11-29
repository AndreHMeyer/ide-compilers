.data
v0_a: 0
v1_b: 0
tmp0: 0
tmp1: 0
.text
_INICIO:
    LDI 5
    STO v0_a
    LDI 3
    STO v1_b
    LD v0_a
    STO tmp0
    LD v1_b
    STO tmp1
    LD tmp0
    SUBI 0
    BLT L4_left_negative
    LD tmp1
    SUBI 0
    BLT L1_true
    JMP L5_same_sign
L4_left_negative:
    LD tmp1
    SUBI 0
    BGE L2_false
L5_same_sign:
    LD tmp0
    SUB tmp1
    BGT L1_true
    JMP L2_false
L1_true:
    LDI 1
    JMP L3_bool_end
L2_false:
    LDI 0
L3_bool_end:
    STO $out_port
    LD v0_a
    STO tmp0
    LD v1_b
    STO tmp1
    LD tmp0
    SUBI 0
    BLT L9_left_negative
    LD tmp1
    SUBI 0
    BLT L7_false
    JMP L10_same_sign
L9_left_negative:
    LD tmp1
    SUBI 0
    BGE L6_true
L10_same_sign:
    LD tmp0
    SUB tmp1
    BLT L6_true
    JMP L7_false
L6_true:
    LDI 1
    JMP L8_bool_end
L7_false:
    LDI 0
L8_bool_end:
    STO $out_port
    LD v0_a
    STO tmp0
    LDI 5
    STO tmp1
    LD tmp0
    SUBI 0
    BLT L14_left_negative
    LD tmp1
    SUBI 0
    BLT L11_true
    JMP L15_same_sign
L14_left_negative:
    LD tmp1
    SUBI 0
    BGE L12_false
L15_same_sign:
    LD tmp0
    SUB tmp1
    BGE L11_true
    JMP L12_false
L11_true:
    LDI 1
    JMP L13_bool_end
L12_false:
    LDI 0
L13_bool_end:
    STO $out_port
    LD v1_b
    STO tmp0
    LDI 3
    STO tmp1
    LD tmp0
    SUBI 0
    BLT L19_left_negative
    LD tmp1
    SUBI 0
    BLT L17_false
    JMP L20_same_sign
L19_left_negative:
    LD tmp1
    SUBI 0
    BGE L16_true
L20_same_sign:
    LD tmp0
    SUB tmp1
    BLE L16_true
    JMP L17_false
L16_true:
    LDI 1
    JMP L18_bool_end
L17_false:
    LDI 0
L18_bool_end:
    STO $out_port
    LD v0_a
    STO tmp0
    LD v1_b
    STO tmp1
    LD tmp0
    SUB tmp1
    BEQ L21_true
    JMP L22_false
L21_true:
    LDI 1
    JMP L23_bool_end
L22_false:
    LDI 0
L23_bool_end:
    STO $out_port
    LD v0_a
    STO tmp0
    LD v1_b
    STO tmp1
    LD tmp0
    SUB tmp1
    BNE L24_true
    JMP L25_false
L24_true:
    LDI 1
    JMP L26_bool_end
L25_false:
    LDI 0
L26_bool_end:
    STO $out_port
    HLT 0
