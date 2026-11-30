.data
v3_vezes: 0
tmp0: 0
tmp1: 0
const0: 32767
tmp2: 0
.text
_INICIO:
L9_main:
    LDI 3
    STO tmp2
    LD tmp2
    STO v3_vezes
    CALL L3_repetir
    HLT 0
L1_ignorada:
    LDI 99
    STO $out_port
    RETURN
L2_mostrar:
    LDI 10
    STO $out_port
    RETURN
L3_repetir:
L4_while:
    LD v3_vezes
    STO tmp0
    LDI 0
    STO tmp1
    LD tmp0
    SUBI 0
    BLT L7_left_negative
    LD tmp1
    SUBI 0
    BLT L6_body
    JMP L8_same_sign
L7_left_negative:
    LD tmp1
    SUBI 0
    BGE L5_end_while
L8_same_sign:
    LD tmp0
    SUB tmp1
    BGT L6_body
    JMP L5_end_while
L6_body:
    CALL L2_mostrar
    LD v3_vezes
    SUBI 1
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
    STO v3_vezes
    JMP L4_while
L5_end_while:
    RETURN
