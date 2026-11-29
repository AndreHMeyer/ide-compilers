.data
v0_a: 0
const0: 32767
v1_b: 0
const1: -32768
tmp0: 0
tmp1: 0
.text
_INICIO:
    LD const0
    STO v0_a
    LD const1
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
    LD v1_b
    STO tmp0
    LD v0_a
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
    LD v1_b
    STO tmp1
    LD tmp0
    SUB tmp1
    BEQ L11_true
    JMP L12_false
L11_true:
    LDI 1
    JMP L13_bool_end
L12_false:
    LDI 0
L13_bool_end:
    STO $out_port
    LD v0_a
    STO tmp0
    LD v1_b
    STO tmp1
    LD tmp0
    SUB tmp1
    BNE L14_true
    JMP L15_false
L14_true:
    LDI 1
    JMP L16_bool_end
L15_false:
    LDI 0
L16_bool_end:
    STO $out_port
    HLT 0
