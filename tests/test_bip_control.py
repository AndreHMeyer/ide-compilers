import itertools
import operator
import unittest
from ide.compiler_service import compile_source
from tests.bip_machine import run


class ControlTests(unittest.TestCase):
    def check(self, source, expected, inputs=()):
        result = compile_source(source)
        self.assertEqual(result.kind, 'success', result.message)
        self.assertIsNone(result.codegen_error, result.message)
        self.assertEqual(run(result.assembly, inputs)[0], expected)
        return result

    def test_all_relations_signed_boundaries(self):
        values = [-32768, -32767, -1025, -1, 0, 1, 1024, 32766, 32767]
        for op, fn in [('<', operator.lt), ('<=', operator.le), ('>', operator.gt),
                       ('>=', operator.ge), ('==', operator.eq), ('!=', operator.ne)]:
            result = compile_source(f'int a,b;input(a,b);print(a {op} b);')
            self.assertIsNone(result.codegen_error, result.message)
            for a,b in itertools.product(values, repeat=2):
                with self.subTest(op=op,a=a,b=b):
                    self.assertEqual(run(result.assembly,[a,b])[0],[int(fn(a,b))])

    def test_if_true_false_and_else(self):
        self.check('int a=2;if(a>1){print(10);}if(a<1){print(99);}print(20);',[10,20])
        for value, expected in [(0,2),(1,1)]:
            self.check('int a;input(a);if(a==1){print(1);}else{print(2);}',[expected],[value])

    def test_while_zero_and_many(self):
        self.check('int i=0;while(i<3){print(i);i=i+1;}while(i<0){print(99);}print(i);',[0,1,2,3])

    def test_do_once_and_many(self):
        self.check('int i=0;do{print(i);i=i+1;}while(i<3);do{i=i+1;}while(false);print(i);',[0,1,2,4])

    def test_for_step_after_body_and_scope(self):
        self.check('int i=9;for(int i=0;i<3;i=i+1){print(i);}print(i);',[0,1,2,9])
        self.check('int i=3;for(i=3;i>0;i=i-1){print(i);}print(i);',[3,2,1,0])
        self.check('for(int i=5;i<3;i=i+1){print(99);}print(7);',[7])

    def test_for_optional_clauses(self):
        self.check('int i=0;for(;i<3;){print(i);i=i+1;}',[0,1,2])
        self.check('int main(){for(;;){print(7);return 0;}}',[7])

    def test_nested_loops_and_conditions(self):
        self.check('''int total=0;for(int i=0;i<3;i=i+1){
            int j=0;while(j<2){if(i==j){total=total+10;}
            else{total=total+1;}j=j+1;}}print(total);''',[24])
        self.check('''int i=0;do{for(int j=0;j<2;j=j+1){
            if(i==0){if(j==0){print(10);}else{print(11);}}
            else{print(20+j);}}i=i+1;}while(i<2);''',[10,11,20,21])

    def test_logical_short_circuit(self):
        # RHS would halt (negative dynamic shift) if it were executed.
        self.check('int n=-1;print(false && ((1<<n)==0),true || ((1<<n)==0));',[0,1])
        self.check('bool a=true,b=false;print(a&&b,a||b,!a,!b,!(a&&b));',[0,1,0,1,1])
        self.check('int a=5;if(a>0 && (a<3 || a==5)){print(1);}else{print(0);}',[1])

    def test_boolean_storage_and_vectors(self):
        self.check('bool v[2];int a=4;v[0]=a>3;v[1]=!v[0];if(v[0]){print(v[1]);}',[0])

    def test_computed_vector_indices_in_loop(self):
        self.check('''int v[4];for(int i=0;i<4;i=i+1){v[i]=i+10;}
            int i=0;while(i<4){if(v[i]>=12){print(v[i]);}i=i+1;}''',[12,13])

    def test_return_inside_nested_control(self):
        self.check('int main(){int i=0;while(true){if(i==2){return 0;}print(i);i=i+1;}}',[0,1])

    def test_invalid_condition_and_unsupported_operand(self):
        self.assertEqual(compile_source('if(1){print(1);}').kind,'semantic_error')
        r=compile_source('float a=1.0;if(a>0.0){print(1);}')
        self.assertTrue(r.codegen_error)
        self.assertFalse(r.assembly)
