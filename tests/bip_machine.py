"""Modelo de teste do subconjunto BIP emitido; NÃO é o simulador Bipide.

Executa assembly textual com memória e acumulador de 16 bits. Serve para
comparar saídas/memória esperadas e detectar perdas de temporários/índices.
"""

def signed(value):
    value &= 65535
    return value - 65536 if value >= 32768 else value


def run(assembly, inputs=()):
    memory, symbols, labels, program = [0] * 2048, {}, {}, []
    cursor = 0
    section = None
    for line in assembly.splitlines():
        line = line.strip()
        if not line:
            continue
        if line in ('.data', '.text'):
            section = line
        elif section == '.data':
            name, values = line.split(':')
            assert name.lower() not in symbols
            symbols[name.lower()] = cursor
            for value in values.split(','):
                value = int(value)
                assert -32768 <= value <= 32767
                assert cursor < 2048
                memory[cursor] = value
                cursor += 1
        elif line.endswith(':'):
            assert line[:-1].lower() not in labels
            labels[line[:-1].lower()] = len(program)
        else:
            op, _, arg = line.partition(' ')
            program.append((op, arg.lower()))
    assert len(program) <= 2048
    acc, index, pc, status = 0, 0, 0, 0
    inputs, output = iter(inputs), []
    returns = []

    def address(arg, offset=0):
        addr = symbols[arg] + offset
        assert 0 <= addr < 2048, (arg, offset)
        return addr

    def read(arg):
        if arg == '$in_port':
            return signed(next(inputs))
        if arg == '$indr':
            return index
        return memory[address(arg)]

    for _ in range(100000):
        op, arg = program[pc]
        pc += 1
        if op == 'HLT':
            return output, {name: memory[addr] for name, addr in symbols.items()}, memory
        if op == 'CALL':
            returns.append(pc)
            pc = labels[arg]
        elif op == 'RETURN':
            assert not arg and returns, 'RETURN sem CALL correspondente'
            pc = returns.pop()
        elif op == 'LDI':
            value = int(arg)
            assert -1024 <= value <= 1023
            acc = value
        elif op == 'LD':
            acc = read(arg)
        elif op == 'STO':
            if arg == '$indr':
                index = acc
            elif arg == '$out_port':
                output.append(acc)
            else:
                memory[address(arg)] = acc
        elif op == 'LDV':
            acc = memory[address(arg, index)]
        elif op == 'STOV':
            memory[address(arg, index)] = acc
        elif op in ('ADD', 'ADDI', 'SUB', 'SUBI', 'AND', 'ANDI', 'OR', 'ORI', 'XOR', 'XORI'):
            immediate = op.endswith('I')
            value = int(arg) if immediate else read(arg)
            if immediate:
                assert -1024 <= value <= 1023
            base = op[:-1] if immediate else op
            acc = signed({'ADD': lambda: acc + value, 'SUB': lambda: acc - value,
                          'AND': lambda: acc & value, 'OR': lambda: acc | value,
                          'XOR': lambda: acc ^ value}[base]())
            status = acc
        elif op == 'NOT':
            assert arg == '0'
            acc = signed(~acc)
            status = acc
        elif op in ('SLL', 'SRL'):
            amount = int(arg)
            assert 0 <= amount <= 15
            acc = signed(acc << amount if op == 'SLL' else (acc & 65535) >> amount)
            status = acc
        elif op in ('JMP', 'BEQ', 'BNE', 'BGE', 'BGT', 'BLE', 'BLT'):
            condition = {'JMP': True, 'BEQ': status == 0, 'BNE': status != 0,
                         'BGE': status >= 0, 'BGT': status > 0,
                         'BLE': status <= 0, 'BLT': status < 0}[op]
            if condition:
                pc = labels[arg]
        else:
            raise AssertionError(f'Instrução desconhecida: {op}')
    raise AssertionError('Programa não terminou no limite de passos')
