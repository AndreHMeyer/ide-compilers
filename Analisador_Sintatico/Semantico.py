from dataclasses import dataclass, field
from Errors import SemanticError


@dataclass
class Symbol:
    name: str
    type: str
    category: str
    scope: str
    position: int
    vector: bool = False
    size: int | None = None
    initialized: bool = False
    used: bool = False
    elements: set = field(default_factory=set)
    parameters: list = field(default_factory=list)
    order: int | None = None
    body_scope: str | None = None


@dataclass
class Value:
    type: str
    position: int
    vector: bool = False
    constant: object = None
    symbol: Symbol | None = None


@dataclass
class Reference:
    symbol: Symbol
    position: int
    index: object = None
    element: bool = False


class Semantico:
    def __init__(self):
        self.reset()

    def reset(self):
        self.symbols = []
        self.bindings = {}  # Uso (posição no fonte) -> símbolo resolvido para gerar ASM.
        self.scopes = [('global', {})]
        self.scope_number = 0
        self.values, self.operators, self.references, self.targets = [], [], [], []
        self.calls, self.functions, self.flows = [], [], []
        self.vector_arguments = {}
        self.warnings = []
        self.warning_keys = set()
        self.declared_type = None
        self.pending = None
        self.declarator = None
        self.recording = None
        self.falls_through = True

    def fail(self, message, position=-1):
        raise SemanticError(message, position)

    def warn(self, message, position):
        key = (message, position)
        if key not in self.warning_keys:
            self.warning_keys.add(key)
            self.warnings.append({'message': message, 'position': position})

    def open_scope(self, label):
        self.scope_number += 1
        self.scopes.append((f'{label}#{self.scope_number}', {}))

    def close_scope(self):
        self.scopes.pop()

    def insert(self, category, vector=False):
        name, typ, pos = self.pending
        scope, entries = self.scopes[-1]
        if name in entries:
            self.fail(f"Identificador '{name}' já declarado no escopo '{scope}'.", pos)
        symbol = Symbol(name, typ, category, scope, pos, vector=vector)
        entries[name] = symbol
        self.symbols.append(symbol)
        return symbol

    def reference(self, call=False):
        token = self.references.pop()
        for _, entries in reversed(self.scopes):
            if token.lexeme in entries:
                symbol = entries[token.lexeme]
                self.bindings[token.position] = symbol
                return Reference(symbol, token.position)
        if call:
            self.fail(f"A rotina '{token.lexeme}' não existe no escopo atual (declare-a antes da chamada).", token.position)
        self.fail(f"Identificador '{token.lexeme}' não declarado no escopo atual ou em seus ancestrais.", token.position)

    def snapshot(self):
        return {id(s): (s.initialized, s.elements.copy()) for s in self.symbols}

    def restore(self, snapshot):
        for s in self.symbols:
            if id(s) in snapshot:
                s.initialized, elements = snapshot[id(s)]
                s.elements = elements.copy()

    def intersect(self, first, second):
        self.restore({key: (init and second.get(key, (False, set()))[0],
                            elements & second.get(key, (False, set()))[1])
                      for key, (init, elements) in first.items()})

    def require_scalar(self, value):
        if value.type == 'void' and value.symbol:
            self.fail(f"A rotina '{value.symbol.name}' é void e não fornece um valor.", value.position)
        if value.vector or value.type == 'void':
            self.fail('A expressão exige um valor escalar não void.', value.position)

    @staticmethod
    def accepts(target, source):
        ranks = {'int': 0, 'float': 1, 'double': 2}
        return target == source or (target in ranks and source in ranks and ranks[source] <= ranks[target])

    def compatible(self, target, value, position):
        self.require_scalar(value)
        if not self.accepts(target, value.type):
            self.fail(f"Tipos incompatíveis: não é possível atribuir {value.type} a {target}.", position)

    def index_reference(self):
        index = self.values.pop()
        ref = self.reference()
        if not ref.symbol.vector:
            self.fail(f"'{ref.symbol.name}' não é um vetor.", ref.position)
        if index.vector or index.type != 'int':
            self.fail('O índice do vetor deve ser int.', index.position)
        if index.constant is not None:
            if index.constant < 0 or (ref.symbol.size is not None and index.constant >= ref.symbol.size):
                self.fail(f"Índice fora dos limites do vetor '{ref.symbol.name}'.", index.position)
        return Reference(ref.symbol, ref.position, index.constant, True)

    def writable(self, ref):
        if ref.symbol.category == 'função':
            self.fail(f"A função '{ref.symbol.name}' não é um destino de atribuição.", ref.position)
        if ref.symbol.vector and not ref.element:
            self.fail(f"Informe o índice do vetor '{ref.symbol.name}' no destino.", ref.position)

    def mark_initialized(self, ref):
        self.writable(ref)
        s = ref.symbol
        if ref.element:
            if ref.index is not None:
                s.elements.add(ref.index)
                if s.size is not None and len(s.elements) == s.size:
                    s.initialized = True
        else:
            s.initialized = True

    def read_reference(self, ref):
        s = ref.symbol
        if s.category == 'função':
            self.fail(f"Use parênteses para chamar a função '{s.name}'.", ref.position)
        s.used = True
        initialized = s.initialized or (ref.element and ref.index is not None and ref.index in s.elements)
        if not initialized:
            suffix = f'[{ref.index if ref.index is not None else "?"}]' if ref.element else ''
            self.warn(f"'{s.name}{suffix}' usado sem inicialização garantida.", ref.position)
        self.values.append(Value(s.type, ref.position, s.vector and not ref.element, symbol=s))

    def dimension(self, symbol):
        value = self.values.pop()
        if value.type != 'int' or value.vector:
            self.fail('O tamanho do vetor deve ser int.', value.position)
        if value.constant is not None and value.constant <= 0:
            self.fail('O tamanho do vetor deve ser positivo.', value.position)
        symbol.size = value.constant

    def check_vector_arguments(self):
        # Uma rotina pode encaminhar um formal [] a outra já declarada.
        # Analise primeiro os chamadores para propagar todas as dimensões conhecidas.
        sizes = {s.position: {s.size} for s in self.symbols if s.vector and s.size is not None}
        for formal in sorted(self.vector_arguments, reverse=True):
            possible = set()
            for param, arg, context in self.vector_arguments[formal]:
                actual = sizes.get(arg.symbol.position, set())
                if param.size is not None and actual - {param.size}:
                    self.fail(f"Dimensão incompatível no {context}: esperado {param.size}, dimensões recebidas {sorted(actual)}.", arg.position)
                possible.update(actual)
            if formal not in sizes:
                sizes[formal] = possible

    def binary(self):
        right, left = self.values.pop(), self.values.pop()
        op, position = self.operators.pop()
        self.require_scalar(left)
        self.require_scalar(right)
        a, b = left.type, right.type
        numeric = {'int': 0, 'float': 1, 'double': 2}
        result = None
        if op in ('+', '-', '*', '/') and a in numeric and b in numeric:
            result = max((a, b), key=numeric.get)
        elif op == '+' and a == b == 'string':
            result = 'string'
        elif op in ('%', '<<', '>>', '&', '|', '^') and a == b == 'int':
            result = 'int'
        elif op in ('&&', '||') and a == b == 'bool':
            result = 'bool'
        elif op in ('==', '!=') and (a == b or a in numeric and b in numeric):
            result = 'bool'
        elif op in ('<', '>', '<=', '>=') and (a in numeric and b in numeric or a == b == 'char'):
            result = 'bool'
        if result is None:
            self.fail(f"Operação '{op}' incompatível entre {a} e {b}.", position)
        # Propagação restrita de constantes para dimensões/índices. Não executa código.
        const = None
        if result == 'int' and left.constant is not None and right.constant is not None:
            x, y = left.constant, right.constant
            if op == '+': const = x + y
            elif op == '-': const = x - y
            elif op == '*': const = x * y
            elif op == '/' and y: const = (abs(x) // abs(y)) * (-1 if (x < 0) != (y < 0) else 1)
            elif op == '%' and y: const = x - ((abs(x) // abs(y)) * (-1 if (x < 0) != (y < 0) else 1)) * y
        self.values.append(Value(result, position, constant=const))

    def execute_action(self, action, token):
        if self.recording is not None and action != 52:
            self.recording.append((action, token))
            return
        pos = token.position if token else -1
        lexeme = token.lexeme if token else ''
        if action == 50:
            self.reset()
        elif action == 1:
            self.declared_type = lexeme
        elif action == 2:
            self.pending = (lexeme, self.declared_type, pos)
        elif action in (3, 4):
            self.declarator = self.insert('vetor' if action == 4 else 'variável', action == 4)
        elif action == 5:
            value = self.values.pop()
            if self.declarator.vector:
                self.fail('Inicialização de vetor por expressão escalar não é permitida; atribua por índice.', self.declarator.position)
            self.compatible(self.declarator.type, value, self.declarator.position)
            self.declarator.initialized = True
        elif action == 6:
            self.dimension(self.declarator)
        elif action == 7:
            ref, value = self.targets.pop(), self.values.pop()
            self.compatible(ref.symbol.type, value, ref.position)
            self.mark_initialized(ref)
        elif action == 8:
            self.mark_initialized(self.targets.pop())
        elif action == 9:
            self.require_scalar(self.values.pop())
        elif action == 10:
            func = self.insert('função')
            self.functions.append((func, self.snapshot()))
            self.open_scope(func.name)
            func.body_scope = self.scopes[-1][0]
            self.falls_through = True
            if func.name == 'main':
                func.used = True
        elif action in (11, 12):
            param = self.insert('parâmetro', action == 12)
            param.initialized = True
            func = self.functions[-1][0]
            param.order = len(func.parameters) + 1
            func.parameters.append(param)
        elif action == 13:
            self.dimension(self.functions[-1][0].parameters[-1])
        elif action == 14:
            pass  # A assinatura já foi construída por #11/#12, inclusive recursão.
        elif action == 15:
            func, state = self.functions.pop()
            if self.falls_through and func.type != 'void' and func.name != 'main':
                self.fail(f"A função '{func.name}' pode terminar sem retornar um valor {func.type}.", func.position)
            self.falls_through = True
            self.close_scope()
            self.restore(state)
        elif action in (18, 19):
            if not self.functions:
                self.fail('return usado fora de uma função.', pos)
            func = self.functions[-1][0]
            typ = func.type
            if action == 18:
                if typ != 'void': self.fail(f"A função '{func.name}' deve retornar um valor {typ}.", pos)
            else:
                value = self.values.pop()
                if typ == 'void': self.fail(f"A rotina void '{func.name}' não pode retornar um valor.", value.position)
                self.require_scalar(value)
                if not self.accepts(typ, value.type):
                    self.fail(f"A função '{func.name}' deve retornar {typ}, mas a expressão é {value.type}.", value.position)
            self.falls_through = False
        elif action == 20:
            self.references.append(token)
        elif action in (21, 22):
            ref = self.reference() if action == 21 else self.index_reference()
            self.writable(ref)
            self.targets.append(ref)
        elif action in (23, 24):
            self.read_reference(self.reference() if action == 23 else self.index_reference())
        elif action == 25:
            ref = self.reference(call=True)
            if ref.symbol.category != 'função': self.fail(f"'{ref.symbol.name}' não é uma função.", ref.position)
            ref.symbol.used = True
            self.calls.append((ref, []))
        elif action == 26:
            self.calls[-1][1].append(self.values.pop())
        elif action == 27:
            ref, args = self.calls.pop()
            params = ref.symbol.parameters
            if len(params) != len(args):
                self.fail(f"Função '{ref.symbol.name}' espera {len(params)} argumento(s), recebeu {len(args)}.", ref.position)
            for param, arg in zip(params, args):
                context = f"argumento {param.order} ('{param.name}') da função '{ref.symbol.name}'"
                if param.vector != arg.vector:
                    expected = 'vetor' if param.vector else 'escalar'
                    received = 'vetor' if arg.vector else 'escalar'
                    self.fail(f"Forma incompatível (escalar/vetor) no {context}: esperado {expected} {param.type}, recebido {received} {arg.type}.", arg.position)
                if param.vector:
                    actual_size = arg.symbol.size
                    if param.size is not None and actual_size is not None and param.size != actual_size:
                        self.fail(f"Dimensão incompatível no {context}: esperado {param.size}, recebido {actual_size}.", arg.position)
                    self.vector_arguments.setdefault(param.position, []).append((param, arg, context))
                    valid = param.type == arg.type
                else:
                    self.require_scalar(arg)
                    valid = self.accepts(param.type, arg.type)
                if not valid:
                    self.fail(f"Tipos incompatíveis no {context}: esperado {param.type}, recebido {arg.type}.", arg.position)
            self.values.append(Value(ref.symbol.type, ref.position, symbol=ref.symbol))
        elif action == 28:
            self.values.pop()
        elif action == 30:
            self.open_scope('bloco')
        elif action == 31:
            self.close_scope()
        elif action == 32:
            value = self.values.pop()
            self.require_scalar(value)
            if value.type != 'bool' or value.vector: self.fail('A condição deve ter tipo bool.', value.position)
            self.condition_constant = value.constant
            if self.flows and self.flows[-1]['kind'] == 'while':
                self.flows[-1].setdefault('condition', value.constant)
            if self.flows and self.flows[-1]['kind'] == 'while':
                self.flows[-1].setdefault('condition', value.constant)
        elif action == 33:
            self.open_scope('for')
            self.flows.append({'kind': 'for', 'step': [], 'entry': self.falls_through})
        elif action == 48:
            self.flows[-1]['before'] = self.snapshot()
            self.condition_constant = True  # for com condição omitida
        elif action == 49:
            self.flows[-1]['condition'] = self.condition_constant
            self.recording = []
        elif action == 52:
            self.flows[-1]['step'] = self.recording
            self.recording = None
        elif action == 34:
            flow = self.flows.pop()
            for a, t in flow['step']: self.execute_action(a, t)
            self.intersect(flow['before'], self.snapshot())
            self.falls_through = flow['entry'] and flow['condition'] is not True
            self.close_scope()
        elif action == 40:
            self.flows.append({'kind': 'if', 'before': self.snapshot(), 'entry': self.falls_through,
                               'condition': self.condition_constant})
            self.falls_through &= self.condition_constant is not False
        elif action == 42:
            self.flows[-1]['then'] = self.snapshot()
            self.flows[-1]['then_exit'] = self.falls_through
            self.falls_through = self.flows[-1]['entry'] and self.flows[-1]['condition'] is not True
            self.restore(self.flows[-1]['before'])
        elif action == 43:
            flow = self.flows.pop()
            self.intersect(flow.get('then', flow['before']), self.snapshot())
            self.falls_through |= flow.get('then_exit', flow['entry'] and flow['condition'] is not True)
        elif action in (44, 46):
            self.flows.append({'kind': 'while' if action == 44 else 'do', 'before': self.snapshot(),
                               'entry': self.falls_through})
        elif action in (45, 47):
            flow = self.flows.pop()
            if action == 45:
                self.intersect(flow['before'], self.snapshot())
                self.falls_through = flow['entry'] and flow['condition'] is not True
            else:
                self.falls_through &= self.condition_constant is not True
        elif action == 51:
            self.check_vector_arguments()
            for s in self.symbols:
                if not s.used:
                    label = 'Rotina ' if s.category == 'função' else ''
                    description = 'declarada e não utilizada' if label else 'declarado e não usado'
                    self.warn(f"{label}'{s.name}' {description} (escopo {s.scope}).", s.position)
            if any((self.values, self.references, self.targets, self.operators, self.calls, self.functions, self.flows)):
                raise RuntimeError('Pilha semântica não foi esvaziada ao final da análise.')
        elif action == 60:
            self.operators.append((lexeme, pos))
        elif 71 <= action <= 79:
            self.binary()
        elif action == 62:
            value = self.values.pop()
            op, where = self.operators.pop()
            self.require_scalar(value)
            allowed = {'-': ('int', 'float', 'double'), '~': ('int',), '!': ('bool',)}
            if value.type not in allowed[op]: self.fail(f"Operador '{op}' incompatível com {value.type}.", where)
            c = -value.constant if op == '-' and value.constant is not None else None
            self.values.append(Value(value.type, where, constant=c))
        elif 63 <= action <= 67:
            typ = {63: 'int', 64: 'float', 65: 'char', 66: 'string', 67: 'bool'}[action]
            constant = int(lexeme, 0 if lexeme.lower().startswith(('0x', '0b')) else 10) if action == 63 else None
            if action == 67:
                constant = lexeme == 'true'
            self.values.append(Value(typ, pos, constant=constant))
        else:
            raise RuntimeError(f'Ação semântica não implementada: {action}')

    def table_rows(self):
        rows = []
        for s in self.symbols:
            state = 'Sim' if s.initialized else 'Parcial' if s.elements else 'Não'
            rows.append({'nome': s.name, 'tipo': s.type, 'modalidade': s.category,
                         'escopo': s.scope, 'vetor': 'Sim' if s.vector else 'Não',
                         'tamanho': s.size if s.size is not None else '',
                         'inicializado': '—' if s.category == 'função' else state,
                         'usado': 'Sim' if s.used else 'Não', 'parametro': s.order or '',
                         'position': s.position})
        return rows
