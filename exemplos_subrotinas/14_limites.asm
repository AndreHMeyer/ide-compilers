.data
v1_n: 0
tmp0: 0
tmp1: 0
const0: 32767
v3_n: 0
v4_bits: 0
tmp2: 0
tmp3: 0
tmp4: 0
tmp5: 0
.text
_INICIO:
L7_main:
    LD const0
    STO tmp4
    LD tmp4
    STO v1_n
    CALL L1_sucessor
    STO $out_port
    LDI -1
    STO tmp4
    LDI 1
    STO tmp5
    LD tmp4
    STO v3_n
    LD tmp5
    STO v4_bits
    CALL L2_deslocar
    STO $out_port
    LDI -1
    STO tmp4
    LDI 1
    STO tmp5
    LD tmp4
    STO v3_n
    LD tmp5
    STO v4_bits
    CALL L2_deslocar
    STO tmp4
    LDI 0
    SUB tmp4
    STO tmp4
    AND const0
    STO tmp5
    LD tmp4
    SRL 15
    ANDI 1
    SLL 15
    STO tmp4
    LD tmp5
    SUB tmp4
    STO $out_port
    HLT 0
L1_sucessor:
    LD v1_n
    ADDI 1
    STO tmp0
    AND const0
    STO tmp1
    LD tmp0
    SRL 15
    ANDI 1
    SLL 15
    STO tmp0
    LD tmp1
    SUB tmp0
    RETURN
L2_deslocar:
    LD v3_n
    STO tmp2
    LD v4_bits
    STO tmp3
    SUBI 0
    BGE L6_valid
    HLT 0
L6_valid:
    LD tmp3
    SUBI 16
    BGE L5_zero
L3_shift:
    LD tmp3
    SUBI 0
    BEQ L4_done
    LD tmp2
    SRL 1
    AND const0
    STO tmp2
    LD tmp3
    SUBI 1
    STO tmp3
    JMP L3_shift
L5_zero:
    LDI 0
    STO tmp2
L4_done:
    LD tmp2
    RETURN
