"""Uso: python gerar_asm.py exemplos_bip/03_vetores.src -o programa.asm"""
import argparse
from pathlib import Path
import sys
from ide.compiler_service import compile_source


def main():
    parser = argparse.ArgumentParser(description='Analisa o fonte e exporta assembly BIP IV.')
    parser.add_argument('fonte', type=Path)
    parser.add_argument('-o', '--saida', type=Path)
    args = parser.parse_args()
    try:
        source = args.fonte.read_text(encoding='utf-8-sig')
    except (OSError, UnicodeError) as error:
        print(f'Erro ao ler fonte: {error}', file=sys.stderr)
        return 1
    result = compile_source(source)
    print(result.message)
    if not result.assembly:
        return 1
    path = args.saida or args.fonte.with_suffix('.asm')
    if path.resolve() == args.fonte.resolve():
        print('Escolha uma saída diferente do arquivo-fonte.', file=sys.stderr)
        return 1
    try:
        path.write_text(result.assembly, encoding='utf-8')
    except OSError as error:
        print(f'Erro ao salvar assembly: {error}', file=sys.stderr)
        return 1
    print(f'Assembly salvo em {path}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
