import json
from pathlib import Path
import unittest

from ide.compiler_service import compile_source
from tests.bip_machine import run


EXAMPLES = Path(__file__).resolve().parents[1] / 'exemplos_subrotinas'


class SubroutineTests(unittest.TestCase):
    def execute(self, source, outputs, inputs=()):
        result = compile_source(source)
        self.assertEqual(result.kind, 'success', result.message)
        self.assertIsNone(result.codegen_error, result.message)
        self.assertEqual(run(result.assembly, inputs)[0], outputs)
        return result

    def semantic_error(self, source, *details):
        result = compile_source(source)
        self.assertEqual(result.kind, 'semantic_error', result.message)
        self.assertFalse(result.assembly)
        self.assertIsNone(result.codegen_error)
        for detail in details:
            self.assertIn(detail, result.message)
        self.assertIsNotNone(result.line)
        self.assertIsNotNone(result.column)
        return result

    def test_examples_match_export_and_execute(self):
        cases = json.loads((EXAMPLES / 'casos.json').read_text(encoding='utf-8'))
        for case in cases:
            with self.subTest(case=case['name']):
                path = EXAMPLES / (case['name'] + '.src')
                source = path.read_text(encoding='utf-8')
                if 'error' in case:
                    self.semantic_error(source, case['error'])
                    self.assertFalse(path.with_suffix('.asm').exists())
                else:
                    result = self.execute(source, case['outputs'])
                    self.assertEqual((EXAMPLES / case['assembly']).read_text(encoding='utf-8'), result.assembly)
                    _, variables, _ = run(result.assembly)
                    for name, values in case.get('memory', {}).items():
                        self.assertEqual(variables[name.lower()], values[0])

    def test_global_initialization_before_main_and_no_fallthrough(self):
        r = self.execute('void skip(){print(99);} int f(){return 4;} int g=f();'
                         'int main(){print(g);return 0;print(55);} g=g+1;', [5])
        self.assertEqual(len(r.warnings), 1)
        self.assertIn("'skip'", r.warnings[0]['message'])

    def test_single_body_and_unique_labels(self):
        r = self.execute('void F(){print(3);} void f(){print(2);} F();f();F();', [3,2,3])
        calls = [line.strip() for line in r.assembly.splitlines() if line.strip().startswith('CALL ')]
        self.assertEqual(calls[0], calls[2])
        self.assertNotEqual(calls[0].lower(), calls[1].lower())
        self.assertEqual(r.assembly.count('STO $out_port'), 2)

    def test_calls_in_for_condition_step_and_body(self):
        self.execute('int next(int x){return x+1;} bool keep(int n){return n<3;}'
                     'for(int i=0;keep(i);i=next(i)){print(next(i));}', [1,2,3])

    def test_three_arguments_evaluated_left_to_right(self):
        self.execute('int n=0; int tick(){n=n+1;return n;}'
                     'void show(int a,int b,int c){print(a,b,c);a=100;}'
                     'show(n,tick()+n,tick());print(n);', [0,2,2,2])

    def test_callee_locals_and_live_caller_values(self):
        self.execute('int g(int x){int y=x+2; return (y+x)-(x-1);}'
                     'int f(int x){int y=x+9;return (x-y)+(g(x)+y);}'
                     'int main(){int y=1; int x; x=f(g(y))+g(9);print(x,y);return 0;}', [23,1])

    def test_input_and_calls_in_index_and_assignment(self):
        self.execute('int read(){int v;input(v);return v;} int f(int x){return x+1;}'
                     'int v[3];v[f(0)]=f(read());print(f(v[f(0)]));', [12], [10])

    def test_early_void_and_do_while_return(self):
        self.execute('void f(bool x){if(x){return;}print(3);}'
                     'int g(){do{return 8;}while(false);}'
                     'f(true);f(false);print(g());',[3,8])

    def test_explicit_array_dimension_and_independent_copies(self):
        self.execute('void f(int a[2],int b[]){a[1]=7;print(b[1],a[1]);}'
                     'int v[2];v[0]=0;v[1]=3;f(v,v);print(v[1]);',[3,7,3])

    def test_nested_call_with_same_vector_formal(self):
        self.execute('int f(int a[],int n){a[0]=a[0]+n;return a[0];}'
                     'int x[1],y[1];x[0]=2;y[0]=3;print(f(x,f(y,10)),x[0],y[0]);',[15,2,3])

    def test_boolean_arrays_and_scalar_element(self):
        self.execute('bool f(bool b[],bool x){b[0]=!x;return b[0];}'
                     'bool b[1];b[0]=true;print(f(b,b[0]),b[0]);',[0,1])

    def test_quantities(self):
        for args, count in [('',0),('1',1),('1,2,3',3)]:
            with self.subTest(args=args):
                self.semantic_error(f'void teste(int x,int y){{}} teste({args});',
                                    "'teste'", 'espera 2', f'recebeu {count}')

    def test_positional_types_and_source_location(self):
        src = 'void processar(int n,bool ativo){}\nprocessar(10, 42);'
        r = self.semantic_error(src, 'argumento 2', "'ativo'", "'processar'", 'esperado bool', 'recebido int')
        self.assertEqual((r.line,r.column), (2,15))
        self.semantic_error('void f(int n,bool b){} f(true,10);', 'argumento 1', 'recebido bool')

    def test_missing_forward_duplicate_and_shadowed(self):
        self.semantic_error('void f(){coisa();} void coisa(){}', "'coisa'", 'não existe')
        self.semantic_error('void f(){} void f(){}', "'f'", 'já declarado')
        self.semantic_error('void f(){} {int f=1;f();}', "'f'", 'não é uma função')

    def test_void_value_and_wrong_return_type(self):
        for stmt in ['int n=f();','print(f());','if(f()){}','g(f());','int h(){return f();}']:
            with self.subTest(stmt=stmt):
                self.semantic_error('void f(){} void g(bool b){} '+stmt, 'void', "'f'")
        self.semantic_error('int h(){return true;}','h','retornar int','bool')
        self.semantic_error('void f(){return 1;}','void',"'f'")
        self.semantic_error('int h(){return;}','h','retornar')

    def test_paths_missing_a_return(self):
        for body in ['', 'if(x){return 1;}', 'while(x){return 1;}',
                     'for(;x;){return 1;}', 'if(x){if(x){return 1;}}else{return 2;}']:
            with self.subTest(body=body):
                self.semantic_error('int f(bool x){'+body+'}', "'f'", 'pode terminar sem retornar')
        self.execute('int f(){if(true){return 3;}} print(f());',[3])

    def test_array_shapes_sizes_and_types(self):
        for source, detail in [
            ('void f(int v[]){} f(5);','escalar/vetor'),
            ('void f(int a){} int x[3]; f(x);','escalar/vetor'),
            ('void f(int v[2]){} int x[3]; f(x);','Dimensão'),
            ('void f(int v[]){} bool x[3]; f(x);','recebido bool'),
            ('void f(int v[2]){} void g(int a[]){f(a);} int x[3];g(x);','Dimensão'),
        ]:
            with self.subTest(source=source):
                self.semantic_error(source, detail, "'f'", 'argumento 1')

    def test_widening_and_types_outside_target(self):
        for typ, arg in [('double','1.2'), ('float','1'), ('char',"'a'"), ('string','"abc"')]:
            with self.subTest(typ=typ):
                r = compile_source(f'void f({typ} x){{print(x);}} f({arg});')
                self.assertEqual(r.kind,'success',r.message)
                self.assertIn(typ,r.codegen_error)
                self.assertFalse(r.assembly)
        self.semantic_error('void f(int a){} f(1.2);','esperado int','recebido float')

    def test_static_storage_limits_and_reentrancy(self):
        for source, detail in [
            ('int f(int x){if(x==0){return 0;}return x+f(x-1);}', 'recursiva'),
            ('int a[700];void f(int v[]){} f(a);', '1024'),
            ('int n=2;void f(int v[n]){}','constante'),
            ('void main(){} main();','main'),
        ]:
            with self.subTest(source=source):
                r = compile_source(source)
                self.assertEqual(r.kind,'success',r.message)
                self.assertIn(detail,r.codegen_error)
                self.assertFalse(r.assembly)

    def test_recompile_after_error_has_identical_state(self):
        src = 'int f(int x){return x+x;} int a; print(f(5));'
        first = self.execute(src,[10])
        self.semantic_error('int x=f(7);', "'f'")
        self.assertEqual(first, self.execute(src,[10]))
