"""Geração BIP IV para o subconjunto inteiro e booleano da linguagem.

Recebe as mesmas ações do parser SLR, após a análise semântica. As referências
já resolvidas preservam o escopo. Expressões formam uma pequena árvore; assim
índices e operandos aninhados não disputam o único acumulador do processador.
"""
from dataclasses import dataclass


class CodeGenerationError(Exception):
    def __init__(self, message, position=-1):
        super().__init__(message)
        self.message, self.position = message, position


@dataclass(frozen=True)
class Expr:
    kind: str
    value: object
    position: int
    args: tuple = ()


class BipGenerator:
    BIN = {'+': 'ADD', '-': 'SUB', '&': 'AND', '|': 'OR', '^': 'XOR'}

    def __init__(self, semantic):
        self.symbols = {s.position: s for s in semantic.symbols}
        self.bindings = semantic.bindings
        self.names = {s.position: f'v{i}_{s.name}' for i, s in enumerate(semantic.symbols)
                      if s.category != 'função'}
        self.data = {}
        self.constants = {}
        self.temps = []
        self.busy = set()
        self.label_number = 0
        self.global_code, self.main_code = [], []
        self.code = self.global_code
        self.main = None
        self.exprs, self.refs, self.targets, self.ops = [], [], [], []
        self.pending = self.declarator = None
        self.type = None
        self.controls = []
        self.condition = None

    def fail(self, message, pos=-1):
        raise CodeGenerationError(message, pos)

    def emit(self, op, operand):
        self.code.append(f'    {op} {operand}')

    def label(self, label):
        self.code.append(label + ':')

    def new_label(self, hint):
        self.label_number += 1
        return f'L{self.label_number}_{hint}'

    def temp(self):
        for name in self.temps:
            if name not in self.busy:
                self.busy.add(name)
                return name
        name = f'tmp{len(self.temps)}'
        self.temps.append(name)
        self.busy.add(name)
        self.allocate(name, [0])
        return name

    def free(self, *names):
        for name in names:
            self.busy.remove(name)

    def allocate(self, name, values, pos=-1):
        if sum(len(v) for v in self.data.values()) + len(values) > 2048:
            self.fail('A seção .data excede as 2048 posições endereçáveis do BIP.', pos)
        self.data[name] = values

    @staticmethod
    def word(value):
        return ((value + 32768) & 65535) - 32768

    def validate_expr(self, expr):
        # O token 32768 só é válido como operando direto de -32768.
        if expr.kind == 'unary' and expr.value == '-' and expr.args[0].kind == 'literal' and expr.args[0].value == 32768:
            return
        if expr.kind == 'literal' and not -32768 <= expr.value <= 32767:
            self.fail('Constante fora do intervalo inteiro de 16 bits (-32768 a 32767).', expr.position)
        for arg in expr.args:
            self.validate_expr(arg)

    def const(self, expr):
        """Avalia apenas expressões constantes, com aritmética de 16 bits."""
        if expr.kind == 'literal':
            return expr.value
        if expr.kind == 'unary':
            x = self.const(expr.args[0])
            if x is None:
                return None
            return self.word(-x if expr.value == '-' else (int(not x) if expr.value == '!' else ~x))
        if expr.kind == 'binary':
            x, y = (self.const(a) for a in expr.args)
            if x is None or y is None:
                return None
            op = expr.value
            if op in ('<<', '>>'):
                if y < 0:
                    self.fail('Deslocamento negativo não é permitido.', expr.position)
                if y >= 16:
                    return 0
                return self.word(x << y if op == '<<' else (x & 65535) >> y)
            values = {'+': lambda: x+y, '-': lambda: x-y, '&': lambda: x&y,
                      '|': lambda: x|y, '^': lambda: x^y,
                      '<': lambda: x<y, '>': lambda: x>y, '<=': lambda: x<=y,
                      '>=': lambda: x>=y, '==': lambda: x==y, '!=': lambda: x!=y,
                      '&&': lambda: bool(x) and bool(y), '||': lambda: bool(x) or bool(y)}
            return self.word(values[op]())
        return None

    def constant_operand(self, value, pos):
        if not -32768 <= value <= 32767:
            self.fail('Constante fora do intervalo inteiro de 16 bits (-32768 a 32767).', pos)
        if -1024 <= value <= 1023:
            return True, value
        if value not in self.constants:
            name = f'const{len(self.constants)}'
            self.constants[value] = name
            self.allocate(name, [value], pos)
        return False, self.constants[value]

    def load_constant(self, value, pos):
        immediate, operand = self.constant_operand(value, pos)
        self.emit('LDI' if immediate else 'LD', operand)

    def direct_operand(self, expr):
        if expr.kind == 'literal':
            return self.constant_operand(expr.value, expr.position)
        if expr.kind == 'ref' and not expr.args:
            return False, self.names[expr.value]
        return None

    def expression(self, expr):
        kind = expr.kind
        if (kind == 'binary' and expr.value in ('<', '>', '<=', '>=', '==', '!=', '&&', '||')) or (kind == 'unary' and expr.value == '!'):
            yes, no, done = (self.new_label(h) for h in ('true', 'false', 'bool_end'))
            self.branch(expr, yes, no)
            self.label(yes)
            self.emit('LDI', 1)
            self.emit('JMP', done)
            self.label(no)
            self.emit('LDI', 0)
            self.label(done)
            return
        if kind == 'literal':
            self.load_constant(expr.value, expr.position)
        elif kind == 'input':
            self.emit('LD', '$in_port')
        elif kind == 'ref':
            if expr.args:
                self.expression(expr.args[0])
                self.emit('STO', '$indr')
                self.emit('LDV', self.names[expr.value])
            else:
                self.emit('LD', self.names[expr.value])
        elif kind == 'unary':
            # -32768 exige literal positivo 32768 na árvore, mas é representável.
            if expr.value == '-' and expr.args[0].kind == 'literal':
                self.load_constant(-expr.args[0].value, expr.position)
                return
            self.expression(expr.args[0])
            if expr.value == '~':
                self.emit('NOT', 0)
            else:
                temp = self.temp()
                self.emit('STO', temp)
                self.emit('LDI', 0)
                self.emit('SUB', temp)
                self.free(temp)
        elif kind == 'binary':
            left, right = expr.args
            if expr.value in ('<<', '>>'):
                self.shift(expr, left, right)
                return
            self.expression(left)
            direct = self.direct_operand(right)
            mnemonic = self.BIN[expr.value]
            if direct is not None:
                immediate, operand = direct
                self.emit(mnemonic + ('I' if immediate else ''), operand)
            else:
                first = self.temp()
                self.emit('STO', first)
                self.expression(right)
                second = self.temp()
                self.emit('STO', second)
                self.emit('LD', first)
                self.emit(mnemonic, second)
                self.free(first, second)

    def branch(self, expr, yes, no):
        """Curto-circuito e comparação assinada sem overflow na subtração."""
        self.validate_expr(expr)
        if expr.kind == 'unary' and expr.value == '!':
            self.branch(expr.args[0], no, yes)
        elif expr.kind == 'binary' and expr.value in ('&&', '||'):
            middle = self.new_label('logic')
            if expr.value == '&&':
                self.branch(expr.args[0], middle, no)
            else:
                self.branch(expr.args[0], yes, middle)
            self.label(middle)
            self.branch(expr.args[1], yes, no)
        elif expr.kind == 'binary' and expr.value in ('<', '>', '<=', '>=', '==', '!='):
            left, right = self.temp(), self.temp()
            self.expression(expr.args[0])
            self.emit('STO', left)
            self.expression(expr.args[1])
            self.emit('STO', right)
            op = expr.value
            if op not in ('==', '!='):
                negative, same = self.new_label('left_negative'), self.new_label('same_sign')
                self.emit('LD', left)
                self.emit('SUBI', 0)
                self.emit('BLT', negative)
                self.emit('LD', right)
                self.emit('SUBI', 0)
                self.emit('BLT', yes if op in ('>', '>=') else no)
                self.emit('JMP', same)
                self.label(negative)
                self.emit('LD', right)
                self.emit('SUBI', 0)
                self.emit('BGE', yes if op in ('<', '<=') else no)
                self.label(same)
            self.emit('LD', left)
            self.emit('SUB', right)
            self.emit({'<': 'BLT', '>': 'BGT', '<=': 'BLE', '>=': 'BGE', '==': 'BEQ', '!=': 'BNE'}[op], yes)
            self.emit('JMP', no)
            self.free(left, right)
        else:
            self.expression(expr)
            self.emit('SUBI', 0)
            self.emit('BNE', yes)
            self.emit('JMP', no)

    def start_control(self, kind):
        frame = {'kind': kind, 'start': self.new_label(kind),
                 'end': self.new_label('end_' + kind)}
        self.controls.append(frame)
        return frame

    def loop_condition(self):
        frame = self.controls[-1]
        body = self.new_label('body')
        self.branch(self.condition, body, frame['end'])
        self.condition = None
        self.label(body)

    def shift(self, expr, left, right):
        mnemonic = 'SLL' if expr.value == '<<' else 'SRL'
        count = self.const(right)
        self.expression(left)
        if count is not None:
            if count < 0:
                self.fail('Deslocamento negativo não é permitido.', right.position)
            if count >= 16:
                self.emit('LDI', 0)
            else:
                self.emit(mnemonic, count)
            return
        # SLL/SRL têm operando imediato. Uma contagem variável exige um laço.
        value, counter = self.temp(), self.temp()
        self.emit('STO', value)
        self.expression(right)
        self.emit('STO', counter)
        loop, done, zero, valid = (self.new_label(s) for s in ('shift', 'done', 'zero', 'valid'))
        self.emit('SUBI', 0)
        self.emit('BGE', valid)
        self.emit('HLT', 0)  # Contagem negativa em execução: interromper, não mascarar.
        self.label(valid)
        self.emit('LD', counter)
        self.emit('SUBI', 16)
        self.emit('BGE', zero)
        self.label(loop)
        self.emit('LD', counter)
        self.emit('SUBI', 0)
        self.emit('BEQ', done)
        self.emit('LD', value)
        self.emit(mnemonic, 1)
        self.emit('STO', value)
        self.emit('LD', counter)
        self.emit('SUBI', 1)
        self.emit('STO', counter)
        self.emit('JMP', loop)
        self.label(zero)
        self.emit('LDI', 0)
        self.emit('STO', value)
        self.label(done)
        self.emit('LD', value)
        self.free(value, counter)

    def assign(self, target, value):
        self.validate_expr(target)
        self.validate_expr(value)
        if not target.args:
            self.expression(value)
            self.emit('STO', self.names[target.value])
            return
        # Preserva o índice do destino antes que a RHS altere ACC e $indr.
        index = self.temp()
        self.expression(target.args[0])
        self.emit('STO', index)
        self.expression(value)
        result = self.temp()
        self.emit('STO', result)
        self.emit('LD', index)
        self.emit('STO', '$indr')
        self.emit('LD', result)
        self.emit('STOV', self.names[target.value])
        self.free(index, result)

    def reference(self, indexed=False):
        symbol = self.refs.pop()
        args = (self.exprs.pop(),) if indexed else ()
        return Expr('ref', symbol.position, symbol.position, args)

    def execute_action(self, action, token):
        pos = token.position if token else -1
        lex = token.lexeme if token else ''
        if action == 1:
            self.type = lex
        elif action == 2:
            self.pending = self.symbols[pos]
        elif action in (3, 4):
            self.declarator = self.pending
            if self.declarator.type not in ('int', 'bool'):
                self.fail('A geração BIP desta etapa aceita variáveis e vetores int ou bool.', pos)
            if action == 3:
                self.allocate(self.names[self.declarator.position], [0], pos)
        elif action == 6:
            dimension = self.exprs.pop()
            self.validate_expr(dimension)
            size = self.const(dimension)
            if size is None or not 1 <= size <= 2048:
                self.fail('O vetor precisa de tamanho constante entre 1 e 2048 para gerar .data.', pos)
            self.allocate(self.names[self.declarator.position], [0] * size, pos)
        elif action == 5:
            self.assign(Expr('ref', self.declarator.position, pos), self.exprs.pop())
        elif action == 7:
            self.assign(self.targets.pop(), self.exprs.pop())
        elif action == 8:
            self.assign(self.targets.pop(), Expr('input', None, pos))
        elif action == 9:
            value = self.exprs.pop()
            self.validate_expr(value)
            self.expression(value)
            self.emit('STO', '$out_port')
        elif action == 10:
            if self.pending.name != 'main' or self.pending.type not in ('int', 'void'):
                self.fail('Nesta etapa, funções gerais não geram ASM. Use comandos globais ou int/void main() sem parâmetros.', pos)
            self.main = self.pending
            self.code = self.main_code
        elif action in (11, 12):
            self.fail('A função main de entrada não pode ter parâmetros nesta etapa.', pos)
        elif action == 15:
            self.code = self.global_code
        elif action in (18, 19):
            if action == 19:
                expr = self.exprs.pop()
                self.validate_expr(expr)
                if self.const(expr) != 0:
                    self.fail('Nesta etapa, main aceita apenas return 0; ou return; quando void.', pos)
            self.emit('HLT', 0)
        elif action == 20:
            self.refs.append(self.bindings[pos])
        elif action in (21, 22):
            self.targets.append(self.reference(action == 22))
        elif action in (23, 24):
            self.exprs.append(self.reference(action == 24))
        elif action == 25:
            self.fail('Chamadas de funções não geram ASM nesta etapa. main() é a entrada automática.', pos)
        elif action == 32:
            self.condition = self.exprs.pop()
        elif action == 40:
            frame = self.start_control('if')
            frame['else'] = self.new_label('else')
            self.branch(self.condition, frame['start'], frame['else'])
            self.condition = None
            self.label(frame['start'])
        elif action == 42:
            frame = self.controls[-1]
            self.emit('JMP', frame['end'])
            self.label(frame['else'])
            frame['has_else'] = True
        elif action == 43:
            frame = self.controls.pop()
            self.label(frame['end'] if frame.get('has_else') else frame['else'])
        elif action in (44, 46):
            frame = self.start_control('while' if action == 44 else 'do')
            self.label(frame['start'])
        elif action == 30:
            if self.condition is not None:
                self.loop_condition()
        elif action == 45:
            frame = self.controls.pop()
            self.emit('JMP', frame['start'])
            self.label(frame['end'])
        elif action == 47:
            frame = self.controls.pop()
            self.branch(self.condition, frame['start'], frame['end'])
            self.condition = None
            self.label(frame['end'])
        elif action == 33:
            self.start_control('for')
        elif action == 48:
            self.label(self.controls[-1]['start'])
        elif action == 49:
            if self.condition is not None:
                self.loop_condition()
            frame = self.controls[-1]
            frame['parent_code'] = self.code
            frame['step'] = []
            self.code = frame['step']
        elif action == 52:
            self.code = self.controls[-1]['parent_code']
        elif action == 34:
            frame = self.controls.pop()
            self.code.extend(frame['step'])
            self.emit('JMP', frame['start'])
            self.label(frame['end'])
        elif action == 60:
            self.ops.append((lex, pos))
        elif 71 <= action <= 79:
            right, left = self.exprs.pop(), self.exprs.pop()
            op, where = self.ops.pop()
            if op not in self.BIN and op not in ('<<', '>>', '<', '>', '<=', '>=', '==', '!=', '&&', '||'):
                self.fail(f"Operador '{op}' fora da geração desta etapa: use +, -, &, |, ^, ~, << ou >>.", where)
            self.exprs.append(Expr('binary', op, where, (left, right)))
        elif action == 62:
            value = self.exprs.pop()
            op, where = self.ops.pop()
            if op not in ('-', '~', '!'):
                self.fail(f"Operador '{op}' fora da geração inteira desta etapa.", where)
            self.exprs.append(Expr('unary', op, where, (value,)))
        elif action == 63:
            value = int(lex, 0 if lex.lower().startswith(('0x', '0b')) else 10)
            if value > 32768:
                self.fail('Constante fora do intervalo de 16 bits.', pos)
            self.exprs.append(Expr('literal', value, pos))
        elif action == 67:
            self.exprs.append(Expr('literal', int(lex == 'true'), pos))
        elif 64 <= action <= 66:
            self.fail('A geração BIP desta etapa aceita somente valores inteiros.', pos)
        elif action not in (14, 30, 31, 50, 51):
            self.fail(f'Ação {action} ainda não suportada na geração BIP.', pos)

    def assembly(self):
        if any((self.exprs, self.refs, self.targets, self.ops, self.busy, self.controls, self.condition)):
            raise RuntimeError('Contexto de geração não foi encerrado.')
        instructions = self.global_code + self.main_code
        if not instructions or instructions[-1] != '    HLT 0':
            instructions = instructions + ['    HLT 0']
        if sum(not line.endswith(':') for line in instructions) > 2048:
            self.fail('O programa excede as 2048 instruções endereçáveis do BIP.')
        lines = ['.data']
        lines += [f'{name}: ' + ', '.join(map(str, values)) for name, values in self.data.items()]
        lines += ['.text', '_INICIO:'] + instructions
        return '\n'.join(lines) + '\n'
