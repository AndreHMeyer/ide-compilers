# IDE Compiladores

Compilador acadêmico com interface desktop em Python/Tkinter para edição e
compilação de uma linguagem com sintaxe semelhante à de C. Integra análise
léxica, análise sintática SLR(1) com WebGALS, análise semântica e geração de
Assembly para o processador BIP IV.

A IDE apresenta diagnósticos, tabela de símbolos e o código Assembly gerado.
A execução dos programas acontece no **Bipide 3.0**, com entrada e saída pelas
portas do processador. O projeto usa apenas a biblioteca padrão do Python e
não precisa de conexão com a internet.

## Requisitos

- **Python 3.10 ou superior**.
- **Tkinter/Tcl/Tk** e uma sessão gráfica para utilizar a interface desktop.
- **Bipide 3.0** para montar e simular o Assembly gerado.

No Windows, inclua Tcl/Tk na instalação do Python. No Linux, pode ser necessário
instalar o pacote `python3-tk`. O Bipide é instalado separadamente e não é
necessário para abrir a IDE ou gerar Assembly.

## Executar a IDE

Na raiz do projeto, execute:

```console
python main.py
```

No Windows, se `python` apontar para o atalho da Microsoft Store, use o
inicializador do Python:

```console
py -3 main.py
```

## Utilizar a IDE

1. Abra um arquivo `.src` ou `.txt`, ou escreva um programa no editor.
2. Pressione **F9** ou clique em **Compilar**.
3. Consulte a aba **Mensagens** para verificar erros e avisos. Os diagnósticos
   indicam linha e coluna quando disponíveis, com destaque no editor.
4. Consulte a **Tabela de Símbolos** para inspecionar nomes, tipos, modalidades,
   escopos, vetores, parâmetros, inicialização e utilização.
5. Na aba **Código Assembly**, use **Copiar ASM** ou **Salvar .asm** para exportar
   o resultado da compilação.

O editor oferece tema escuro, fonte monoespaçada, desfazer/refazer, rolagem e
áreas redimensionáveis. A interface confirma alterações pendentes antes de
fechar ou substituir o arquivo.

Avisos de símbolos não utilizados ou de possível leitura sem inicialização
não impedem a geração. Erros de análise ou recursos incompatíveis com o alvo
impedem a disponibilização do Assembly. Alterar o fonte, criar ou abrir um
arquivo invalida o Assembly anterior; compile novamente para exportá-lo.

| Ação | Atalho |
| --- | --- |
| Novo arquivo | Ctrl+N |
| Abrir arquivo | Ctrl+O |
| Salvar | Ctrl+S |
| Salvar como | Ctrl+Shift+S |
| Compilar | F9 |

## Gerar Assembly pela linha de comando

A CLI utiliza o mesmo serviço de compilação da interface gráfica:

```console
python gerar_asm.py exemplos_subrotinas/07_chamada_aninhada.src
```

Sem indicar uma saída, o comando grava um arquivo `.asm` com o mesmo nome e no
mesmo diretório do fonte. Para escolher o destino:

```console
python gerar_asm.py exemplos_subrotinas/07_chamada_aninhada.src -o programa.asm
```

O comando apresenta os diagnósticos e retorna um código de erro quando não
consegue ler, compilar ou exportar o programa. A compilação pela CLI não exige
uma sessão gráfica.

## Linguagem e recursos

A linguagem permite declarações, atribuições, vetores, blocos com escopo,
condicionais `if`/`else`, laços `while`, `do`/`while` e `for`, funções,
procedimentos e os comandos `input` e `print`.

A análise semântica verifica declaração e visibilidade dos símbolos,
compatibilidade de tipos, argumentos, retornos e inicialização. O gerador BIP IV
suporta valores `int` e `bool`, procedimentos com retorno `void`, soma,
subtração, operações bit a bit, deslocamentos, comparações e operações lógicas.

As rotinas devem ser declaradas antes da chamada. Parâmetros escalares e
vetoriais são passados por cópia, e os argumentos são avaliados da esquerda
para a direita. Chamadas podem participar de expressões, atribuições, índices,
condições e retornos.

```c
int dobro(int x) {
    return x + x;
}

int main() {
    print(dobro(dobro(5)));
    return 0;
}
```

Ao executar o Assembly desse programa no Bipide, a porta de saída recebe `20`.
Os comandos globais executam antes de `main`, quando ela existe. A entrada
aceita `int main()` ou `void main()`, sem parâmetros. Programas sem `main`
executam os comandos globais.

### Limitações da geração BIP IV

A análise da linguagem aceita construções que não possuem tradução para o alvo.
Nesses casos, a IDE informa a limitação e não disponibiliza Assembly parcial.

- `float`, `double`, `char` e `string` não são traduzidos pelo gerador.
- Multiplicação, divisão e resto não são suportados em expressões executáveis.
- Chamadas recursivas e chamadas explícitas a `main` são rejeitadas.
- As dimensões de armazenamento dos vetores devem ser constantes. Parâmetros
  vetoriais podem omitir a dimensão, como em `int valores[]`.
- Índices dinâmicos não recebem verificação de limites durante a execução.
- Inteiros usam palavras com sinal de 16 bits, de −32768 a 32767. O programa
  deve caber em 1.024 palavras de dados e 2.048 instruções, incluindo temporários.
- Em `int main()`, o retorno explícito deve ser `return 0;`; em `void main()`,
  use `return;`.

## Executar o Assembly no Bipide

1. Compile o fonte e salve o `.asm` pela IDE ou pela CLI.
2. No Bipide 3.0, abra um documento do tipo **Assembly** e carregue o arquivo
   gerado ou cole seu conteúdo.
3. Selecione o processador **BIP IV**, compile e inicie a simulação.
4. Forneça os valores de `input` pela porta de entrada e acompanhe cada escrita
   de `print` na porta de saída.

A porta de saída exibe valores numéricos; ela não funciona como um console de
texto. Para programas com várias saídas, acompanhe as escritas durante a simulação.

## Exemplos

| Diretório | Conteúdo |
| --- | --- |
| [exemplos](exemplos/) | Sintaxe básica e casos de erro léxico e sintático |
| [exemplos_semanticos](exemplos_semanticos/) | Escopos, tipos, inicialização e avisos |
| [exemplos_bip](exemplos_bip/) | Variáveis, vetores, entrada/saída e operações com Assembly correspondente |
| [exemplos_controle](exemplos_controle/) | Comparações, condicionais e laços |
| [exemplos_subrotinas](exemplos_subrotinas/) | Funções, procedimentos, parâmetros por cópia e chamadas aninhadas |

Alguns exemplos contêm erros intencionais para demonstrar os diagnósticos.
As entradas e saídas esperadas dos exemplos de sub-rotinas estão no
[manifesto de casos](exemplos_subrotinas/casos.json).

## Estrutura do projeto

```text
main.py                              Entrada da interface desktop
gerar_asm.py                         Interface de linha de comando
ide/
    app.py                           Editor, arquivos e apresentação dos resultados
    compiler_service.py              Serviço compartilhado de compilação
    bip_codegen.py                   Representação intermediária e gerador BIP IV
Analisador_Sintatico/
    Constants.py                     Tokens e tabelas de análise
    LexicoRuntime.py                 Analisador léxico utilizado pela aplicação
    Sintatico.py                     Parser SLR(1)
    Semantico.py                     Símbolos, escopos, tipos e análise de fluxo
    Token.py                         Representação dos tokens
    Errors.py                        Exceções dos analisadores
Analisador_Sintatico_Semantica.vgls    Especificação do WebGALS
exemplos*/                           Programas de exemplo
tests/                              Testes automatizados e integração com Bipide
docs/                               Documentação técnica e registros de validação
```

O serviço `compile_source`, em `ide/compiler_service.py`, coordena os
analisadores e o gerador sem depender de Tkinter. O parser fornece as ações
semânticas usadas na validação e na construção do código. Antes de reexportar
os analisadores pelo WebGALS, preserve as implementações de análise semântica
e de integração com a aplicação.

## Testes

Para executar a suíte completa na raiz do projeto:

```console
python -m unittest discover -s tests -v
```

Os testes de interface utilizam widgets Tkinter e precisam de sessão gráfica.
Para executar apenas os testes dos analisadores, do serviço e da geração:

```console
python -m unittest tests.test_compiler_service tests.test_semantics tests.test_bip_codegen tests.test_bip_control tests.test_subrotinas -v
```

A validação com os componentes originais do Bipide requer Windows PowerShell
5.1 e uma instalação local do simulador. Ajuste `-BipidePath` para essa instalação:

```powershell
powershell -NoProfile -STA -ExecutionPolicy Bypass -File tests/run_bipide.ps1 -BipidePath D:\Bipide
```

O script lê `exemplos_subrotinas/casos.json`, monta e executa os arquivos
Assembly indicados e grava os resultados em `docs/validacao_subrotinas.json`.
Os detalhes da convenção de chamada, dos limites do alvo e da validação estão
na [documentação técnica de sub-rotinas](docs/subrotinas.md).
