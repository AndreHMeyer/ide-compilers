.data
v0_dados: 0, 0, 0
tmp0: 0
tmp1: 0
v4_i: 0
tam89: 0
v5_anterior: 0
tmp2: 0
tmp3: 0
const0: 32767
tam194: 0
tmp4: 0
tmp5: 0
v9_outro: 0, 0
tmp6: 0
tmp7: 0
v7_v: 0, 0, 0
v3_v: 0, 0, 0
argvec0: 0, 0, 0
.text
_INICIO:
L6_main:
    LDI 0
    STO tmp6
    LDI 10
    STO tmp7
    LD tmp6
    STO $indr
    LD tmp7
    STOV v0_dados
    LDI 1
    STO tmp6
    LDI 20
    STO tmp7
    LD tmp6
    STO $indr
    LD tmp7
    STOV v0_dados
    LDI 2
    STO tmp6
    LDI 30
    STO tmp7
    LD tmp6
    STO $indr
    LD tmp7
    STOV v0_dados
    LDI 0
    STO tmp6
    LDI 2
    STO tmp7
    LD tmp6
    STO $indr
    LD tmp7
    STOV v9_outro
    LDI 1
    STO tmp6
    LDI 3
    STO tmp7
    LD tmp6
    STO $indr
    LD tmp7
    STOV v9_outro
    LDI 0
    STO tmp6
L7_copia:
    LD tmp6
    SUBI 3
    BGE L8_fim_copia
    LD tmp6
    STO $indr
    LDV v0_dados
    STOV argvec0
    LD tmp6
    ADDI 1
    STO tmp6
    JMP L7_copia
L8_fim_copia:
    CALL L1_mudarGlobal
    STO tmp6
    LDI 0
    STO tmp7
L9_copia:
    LD tmp7
    SUBI 3
    BGE L10_fim_copia
    LD tmp7
    STO $indr
    LDV argvec0
    STOV v3_v
    LD tmp7
    ADDI 1
    STO tmp7
    JMP L9_copia
L10_fim_copia:
    LDI 3
    STO tam89
    LD tmp6
    STO v4_i
    CALL L2_consultar
    STO $out_port
    LDI 0
    STO $indr
    LDV v0_dados
    STO $out_port
    LDI 0
    STO tmp6
L11_copia:
    LD tmp6
    SUBI 2
    BGE L12_fim_copia
    LD tmp6
    STO $indr
    LDV v9_outro
    STOV v7_v
    LD tmp6
    ADDI 1
    STO tmp6
    JMP L11_copia
L12_fim_copia:
    LDI 2
    STO tam194
    CALL L3_encaminhar
    STO $out_port
    LDI 0
    STO $indr
    LDV v9_outro
    STO $out_port
    LDI 0
    STO tmp6
L13_copia:
    LD tmp6
    SUBI 3
    BGE L14_fim_copia
    LD tmp6
    STO $indr
    LDV v0_dados
    STOV v7_v
    LD tmp6
    ADDI 1
    STO tmp6
    JMP L13_copia
L14_fim_copia:
    LDI 3
    STO tam194
    CALL L3_encaminhar
    STO $out_port
    HLT 0
L1_mudarGlobal:
    LDI 0
    STO tmp0
    LDI 99
    STO tmp1
    LD tmp0
    STO $indr
    LD tmp1
    STOV v0_dados
    LDI 1
    RETURN
L2_consultar:
    LDI 0
    STO v5_anterior
    LDI 0
    STO $indr
    LDV v3_v
    STO v5_anterior
    LDI 0
    STO tmp2
    LDI 100
    STO tmp3
    LD tmp2
    STO $indr
    LD tmp3
    STOV v3_v
    LD v5_anterior
    STO tmp2
    LD v4_i
    STO $indr
    LDV v3_v
    STO tmp3
    LD tmp2
    ADD tmp3
    STO tmp2
    AND const0
    STO tmp3
    LD tmp2
    SRL 15
    ANDI 1
    SLL 15
    STO tmp2
    LD tmp3
    SUB tmp2
    RETURN
L3_encaminhar:
    LDI 1
    STO tmp4
    LDI 0
    STO tmp5
L4_copia:
    LD tmp5
    SUB tam194
    BGE L5_fim_copia
    LD tmp5
    STO $indr
    LDV v7_v
    STOV v3_v
    LD tmp5
    ADDI 1
    STO tmp5
    JMP L4_copia
L5_fim_copia:
    LD tam194
    STO tam89
    LD tmp4
    STO v4_i
    CALL L2_consultar
    RETURN
