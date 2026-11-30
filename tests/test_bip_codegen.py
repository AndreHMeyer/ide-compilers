import unittest
from ide.compiler_service import compile_source
from tests.bip_machine import run


class BipCodeTests(unittest.TestCase):
    def generate(self, source):
        result = compile_source(source)
        self.assertEqual(result.kind, 'success', result.message)
        self.assertIsNone(result.codegen_error, result.message)
        self.assertTrue(result.assembly)
        return result

    def outputs(self, source, expected, inputs=()):
        result = self.generate(source)
        self.assertEqual(run(result.assembly, inputs)[0], expected)
        return result

    def test_declarations_data_and_all_assignment_forms(self):
        self.outputs('''int a,b,c,v[3],w[2]; a=5; b=a; c=9;
            v[0]=a; v[1]=8; w[0]=v[1]; c=w[0];
            print(a,b,c,v[0],v[1],w[0],42);''', [5,5,8,5,8,8,42])

    def test_input_scalar_vector_and_computed_index(self):
        self.outputs('''int a,i=0,v[3]; input(a,v[i+1],v[2]);
            print(a,v[1],v[2]);''', [7,12,-3], [7,12,-3])

    def test_noncommutative_and_parentheses(self):
        self.outputs('''int a=20,b=5,c=2;
            print(a-b-c, a-(b-c), (a-b)-(b+c), -a, ~(a-b));''', [13,17,8,-20,-16])

    def test_whiteboard_computed_indices(self):
        self.outputs('''int i=0,a=1,b=1,c=2,d=1;
            int v[4],x[4],z[4];
            x[0]=10;x[1]=20;x[2]=50;x[3]=60;
            z[0]=1;z[1]=2;z[2]=7;z[3]=8;
            v[i+1]=x[a+b]-z[c+d-1]; print(v[1]);''', [43])

    def test_nested_vector_indices_and_aliasing(self):
        self.outputs('''int v[4];v[0]=1;v[1]=2;v[2]=3;v[3]=9;
            v[v[0]]=v[v[1]]-(v[0]+v[v[2]]); print(v[1]);''', [-7])

    def test_bitwise_operands_in_vectors(self):
        self.outputs('''int v[2];v[0]=12;v[1]=10;
            print(v[0]&v[1],v[0]|v[1],v[0]^v[1],~v[0],v[0]<<2,v[1]>>1);''', [8,14,6,-13,48,5])

    def test_dynamic_shifts(self):
        for count in [0,1,4,15,16,31,32767]:
            with self.subTest(count=count):
                value = ((3 << count) & 65535) if count < 16 else 0
                value = value-65536 if value >= 32768 else value
                self.outputs('int n;input(n);print(3<<n, -1>>n);',
                             [value, (65535 >> count) if count else -1], [count])
        self.outputs('int v[2];v[0]=12;v[1]=2;print(v[0]>>v[1]);', [3])

    def test_dynamic_shift_negative_stops(self):
        self.outputs('int n;input(n);print(8<<n);print(99);', [], [-1])

    def test_large_constants_and_word_overflow(self):
        self.outputs('print(32767,-32768,1024,-1025,0x20,0b11,32767+1);',
                     [32767,-32768,1024,-1025,32,3,-32768])

    def test_scope_names_case_insensitive_target(self):
        self.outputs('int x=1;int X=2;{int x=3;print(x);}print(x,X);', [3,1,2])

    def test_main_entry(self):
        r=self.outputs('int main(){int a=1,b=2;print(a+b);return 0;}', [3])
        self.assertFalse(r.warnings)
        self.outputs('void main(){print(7);return;}', [7])
        self.outputs('int g=3;int main(){print(g);} g=5;', [5])

    def test_unsupported_never_returns_partial_asm(self):
        for src in ['int x=1;print(x*2);','float x=2.0;','print("a");',
                    'int f(){return 1;} print(f()*2);','int n=3;int v[n];',
                    'int main(int x){print(x);}', 'print(32768);',
                    'print(1<<-1);', 'print(1<<32768);', 'int v[32768-32767];', 'int main(){return 1;}']:
            with self.subTest(source=src):
                r=compile_source(src)
                self.assertEqual(r.kind,'success',r.message)
                self.assertTrue(r.codegen_error)
                self.assertFalse(r.assembly)
                self.assertIn('Assembly não gerado',r.message)

    def test_errors_and_reset(self):
        self.outputs('int x=3;print(x);',[3])
        for src in ['print(x);','int x="a";','int x=;','int x=@;']:
            r=compile_source(src)
            self.assertNotEqual(r.kind,'success')
            self.assertFalse(r.assembly)
        self.outputs('int y=8;print(y);',[8])

    def test_warnings_do_not_block_generation(self):
        r=self.generate('int x;print(x);')
        self.assertTrue(r.warnings)
        self.assertTrue(r.assembly)

    def test_temporary_reuse(self):
        r=self.outputs('int a=10,b=3,c=2;'+ 'print(a-(b-c));'*30, [9]*30)
        self.assertLessEqual(sum(line.startswith('tmp') for line in r.assembly.splitlines()),3)

    def test_memory_and_program_limits(self):
        for src in ['int v[2048];int x;', 'print(1);'*1024]:
            r=compile_source(src)
            self.assertTrue(r.codegen_error)
            self.assertFalse(r.assembly)
