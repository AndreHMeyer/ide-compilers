.data
v0_quantidade: 0
tmp0: 0
tmp1: 0
.text
_INICIO:
    LD $in_port
    STO v0_quantidade
    LDI 12
    STO tmp0
    LD v0_quantidade
    STO tmp1
    SUBI 0
    BGE L4_valid
    HLT 0
L4_valid:
    LD tmp1
    SUBI 16
    BGE L3_zero
L1_shift:
    LD tmp1
    SUBI 0
    BEQ L2_done
    LD tmp0
    SLL 1
    STO tmp0
    LD tmp1
    SUBI 1
    STO tmp1
    JMP L1_shift
L3_zero:
    LDI 0
    STO tmp0
L2_done:
    LD tmp0
    STO $out_port
    LDI 12
    STO tmp0
    LD v0_quantidade
    STO tmp1
    SUBI 0
    BGE L8_valid
    HLT 0
L8_valid:
    LD tmp1
    SUBI 16
    BGE L7_zero
L5_shift:
    LD tmp1
    SUBI 0
    BEQ L6_done
    LD tmp0
    SRL 1
    STO tmp0
    LD tmp1
    SUBI 1
    STO tmp1
    JMP L5_shift
L7_zero:
    LDI 0
    STO tmp0
L6_done:
    LD tmp0
    STO $out_port
    HLT 0
