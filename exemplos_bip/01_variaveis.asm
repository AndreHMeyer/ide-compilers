.data
v0_a: 0
v1_b: 0
v2_c: 0
.text
_INICIO:
    LDI 5
    STO v0_a
    LD v0_a
    STO v1_b
    LD v0_a
    ADD v1_b
    SUBI 3
    STO v2_c
    LD v0_a
    STO $out_port
    LD v1_b
    STO $out_port
    LD v2_c
    STO $out_port
    LDI 42
    STO $out_port
    HLT 0
