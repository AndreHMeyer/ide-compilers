.data
v1_a: 0
v2_b: 0
v3_c: 0
.text
_INICIO:
    LDI 0
    STO v1_a
    LDI 1
    STO v2_b
    LD v1_a
    ADD v2_b
    STO v3_c
    LD v3_c
    STO $out_port
    HLT 0
