import unittest
from ide.compiler_service import compile_source


class SemanticTests(unittest.TestCase):
    def success(self, text):
        r = compile_source(text)
        self.assertEqual(r.kind, 'success', r.message)
        return r

    def error(self, text, message):
        r = compile_source(text)
        self.assertEqual(r.kind, 'semantic_error', r.message)
        self.assertIn(message, r.message)
        return r

    def test_declarations_and_modalities(self):
        r = self.success('int g; int v[3]; int f(int p, int a[]) {int local; return p;}')
        self.assertEqual([s['modalidade'] for s in r.symbols], ['variável', 'vetor', 'função', 'parâmetro', 'parâmetro', 'variável'])
        self.assertEqual(r.symbols[3]['escopo'], r.symbols[5]['escopo'])
        self.assertEqual(r.symbols[4]['vetor'], 'Sim')

    def test_unicity_and_parameter_scope(self):
        for s in ['int x; int x;', 'int f(int p){int p; return p;}', 'int f(int p,int p){return p;}', 'int f; void f(){}']:
            with self.subTest(s=s): self.error(s, 'já declarado')

    def test_visibility(self):
        for s in ['x=1;', '{int x;} x=1;', '{int x;} {print(x);}', 'void f(){int x;} void g(){print(x);}', 'for(int i=0;i<2;i=i+1){} print(i);']:
            with self.subTest(s=s): self.error(s, 'não declarado')

    def test_shadowing_and_ancestor_lookup(self):
        r = self.success('int x=1; {print(x); int x=2; print(x);} print(x);')
        self.assertEqual(len(r.symbols), 2)
        self.assertNotEqual(r.symbols[0]['escopo'], r.symbols[1]['escopo'])
        self.assertFalse(r.warnings)

    def test_uninitialized_is_warning(self):
        r = self.success('int x; print(x);')
        self.assertEqual(len(r.warnings), 1)
        self.assertIn('sem inicialização', r.warnings[0]['message'])
        self.assertEqual(r.warnings[0]['column'], 14)

    def test_unused_is_warning(self):
        r = self.success('int x=1;')
        self.assertIn('não usado', r.warnings[0]['message'])

    def test_assignment_and_input_are_not_reads(self):
        for s in ['int x; x=2; print(x);', 'int x; input(x); print(x);']:
            self.assertFalse(self.success(s).warnings)
        self.assertTrue(self.success('int x; x=x+1;').warnings)

    def test_types(self):
        for s in ['int x="abc";', 'bool x=2;', 'string x="a"*"b";', "char x='a'+'b';", 'int x=1.2;', 'int x=1.0%2;', 'print(!1);', 'print(~true);', 'if(1){}']:
            with self.subTest(s=s): self.error(s, 'incompatív' if 'if(' not in s else 'bool')
        self.success('double a=1; float b=2; string s="a"+"b"; bool c=1<2; print(a+b,s,c);')

    def test_operator_precedence_and_nested_calls(self):
        r = self.success('int f(int x){return x;} int y=f(f(1))+f(2)*3; print(y, -1, ~1, !false, true||false&&true);')
        self.assertFalse(r.warnings)

    def test_vectors_and_element_initialization(self):
        r = self.success('int v[2]; v[0]=1; print(v[0],v[1]);')
        self.assertEqual(len(r.warnings), 1)
        self.assertIn('v[1]', r.warnings[0]['message'])
        self.assertEqual(r.symbols[0]['inicializado'], 'Parcial')
        self.assertFalse(self.success('int v[2]; input(v[0],v[1]); print(v[0],v[1]);').warnings)
        for s, msg in [('int v[2]; v[2]=1;', 'limites'), ('int v[2]; v[true]=1;', 'índice'), ('int x; x[0]=1;', 'não é um vetor'), ('int v[0];', 'positivo'), ('int v[1.2];', 'tamanho'), ('int v[2]; v=1;', 'índice')]:
            self.error(s, msg)

    def test_nested_index_and_call_context(self):
        r = self.success('int f(int x){return x;} int v[4]; int i=0; v[i+f(1)]=f(2); print(v[i+f(1)]);')
        self.assertNotEqual(r.kind, 'unexpected_error')

    def test_functions(self):
        self.success('int f(int x){if(x==0){return 1;} return f(x-1);} print(f(3));')
        self.success('void f() {return;} f();')
        for s,msg in [('int f(int x){return x;} f();', 'argumento'), ('int f(int x){return x;} f("a");', 'incompatíveis'), ('int x=1; x();', 'não é uma função'), ('int f(){return 1;} print(f);', 'parênteses'), ('void f(){return;} int x=f();', 'void'), ('return;', 'fora'), ('void f(){return 1;}', 'void'), ('int f(){return;}', 'retornar')]:
            self.error(s,msg)

    def test_vector_parameters(self):
        self.success('int f(int a[]){return a[0];} int v[1]; v[0]=1; print(f(v));')
        self.error('int f(int a[]){return a[0];} int x=1; print(f(x));', 'escalar/vetor')

    def test_branch_initialization(self):
        self.assertTrue(self.success('int x; if(true){x=1;} print(x);').warnings)
        self.assertFalse(self.success('int x; if(true){x=1;} else{x=2;} print(x);').warnings)
        self.assertTrue(self.success('int x; if(true){x=1;} else{print(x);} print(x);').warnings)

    def test_loops_initialization(self):
        self.assertTrue(self.success('int x; while(false){x=1;} print(x);').warnings)
        self.assertFalse(self.success('int x; do{x=1;}while(false); print(x);').warnings)
        self.assertTrue(self.success('int x; for(;false;){x=1;} print(x);').warnings)

    def test_for_step_is_analyzed_after_body(self):
        r = self.success('int x; for(int i=0;i<1;x=x+1){x=1; i=i+1;}')
        self.assertFalse(r.warnings, r.message)
        self.assertTrue(self.success('int x; for(int i=0;i<1;x=x+1){x=1; i=i+1;} print(x);').warnings)
        self.error('for(;;z=z+1){}', 'não declarado')
        for init in ['', 'int i=0']:
            for cond in ['', 'true']:
                for step in ['', 'x=x+1']:
                    self.success(f'int x=0; for({init};{cond};{step}){{}}')

    def test_function_definition_does_not_initialize_global(self):
        r = self.success('int x; void f(){x=1;} print(x);')
        self.assertTrue(any('sem inicialização' in w['message'] for w in r.warnings))

    def test_fresh_state(self):
        self.success('int x=1; print(x);')
        self.error('print(x);', 'não declarado')
        self.assertEqual(len(self.success('int x;').symbols), 1)
