.data
v1_preencher: 0
v2_numero: 0
v3_vetor: 0, 0
tmp0: 0
tmp1: 0
const0: 32767
tmp2: 0
.text
_INICIO:
L6_main:
    LDI 1
    STO tmp2
    LD tmp2
    STO v1_preencher
    CALL L1_lerLocal
    STO $out_port
    LDI 0
    STO tmp2
    LD tmp2
    STO v1_preencher
    CALL L1_lerLocal
    STO $out_port
    HLT 0
L1_lerLocal:
    LDI 0
    STO v2_numero
    LDI 1
L2_zera_local:
    STO tmp0
    STO $indr
    LDI 0
    STOV v3_vetor
    LD tmp0
    SUBI 1
    BGE L2_zera_local
    LD v1_preencher
    SUBI 0
    BNE L3_if
    JMP L5_else
L3_if:
    LDI 5
    STO v2_numero
    LDI 1
    STO tmp0
    LDI 7
    STO tmp1
    LD tmp0
    STO $indr
    LD tmp1
    STOV v3_vetor
L5_else:
    LD v2_numero
    STO tmp0
    LDI 1
    STO $indr
    LDV v3_vetor
    STO tmp1
    LD tmp0
    ADD tmp1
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
