.data
v1_n: 0
tmp0: 0
tmp1: 0
v3_valor: 0
tmp2: 0
.text
_INICIO:
L8_main:
    LDI 2
    STO tmp2
    LD tmp2
    STO v1_n
    CALL L1_positivo
    STO $out_port
    LDI -1
    STO tmp2
    LD tmp2
    STO v1_n
    CALL L1_positivo
    STO $out_port
    LDI 0
    SUBI 0
    BNE L12_logic
    JMP L10_false
L12_logic:
    LDI 1
    STO tmp2
    LD tmp2
    STO v3_valor
    CALL L7_registrar
    SUBI 0
    BNE L9_true
    JMP L10_false
L9_true:
    LDI 1
    JMP L11_bool_end
L10_false:
    LDI 0
L11_bool_end:
    STO $out_port
    LDI 1
    SUBI 0
    BNE L13_true
    JMP L16_logic
L16_logic:
    LDI 0
    STO tmp2
    LD tmp2
    STO v3_valor
    CALL L7_registrar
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
    LDI 1
    STO tmp2
    LD tmp2
    STO v1_n
    CALL L1_positivo
    STO tmp2
    LD tmp2
    STO v3_valor
    CALL L7_registrar
    SUBI 0
    BNE L17_if
    JMP L19_else
L17_if:
    LDI 42
    STO $out_port
L19_else:
    HLT 0
L1_positivo:
    LD v1_n
    STO tmp0
    LDI 0
    STO tmp1
    LD tmp0
    SUBI 0
    BLT L5_left_negative
    LD tmp1
    SUBI 0
    BLT L2_true
    JMP L6_same_sign
L5_left_negative:
    LD tmp1
    SUBI 0
    BGE L3_false
L6_same_sign:
    LD tmp0
    SUB tmp1
    BGT L2_true
    JMP L3_false
L2_true:
    LDI 1
    JMP L4_bool_end
L3_false:
    LDI 0
L4_bool_end:
    RETURN
L7_registrar:
    LDI 8
    STO $out_port
    LD v3_valor
    RETURN
