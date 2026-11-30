# Sexta etapa do compilador

A entrega acrescenta chamadas de funções e procedimentos ao gerador BIP IV da IDE. Os 15 arquivos assembly da entrega passaram pelo montador e pelo simulador originais do Bipide 3.0 em 29/11/2026. Os dois exemplos de erro foram rejeitados antes da geração. As saídas esperadas estão no [manifesto](../exemplos_subrotinas/casos.json) e as observadas no [registro de execução](validacao_subrotinas.json).

## Requisitos do professor

| Requisito | Valor | Evidência de atendimento |
| --- | ---: | --- |
| Rótulos e chamadas de sub-rotinas | 1 | Um corpo por símbolo. O caso 16 chama o mesmo procedimento três vezes, volta ao laço e encerra com a pilha vazia. |
| Parâmetros por cópia | 3 | O caso 02 termina com 10 na variável original e 100 no resultado. O caso 11 verifica cópias de vetores de comprimentos diferentes e uma alteração no global durante a avaliação dos argumentos. |
| Retorno em expressões e atribuições | 2 | Os casos 03, 04, 07 e 12 executam somas de chamadas, retorno de outra chamada, argumentos aninhados e saídas antecipadas. |
| Compatibilidade de tipo, ordem e quantidade | 3 | Testes do semântico cobrem quantidade insuficiente/excessiva, inversão de tipos, escalares, vetores, dimensões e promoção numérica. O caso 15 verifica a ordem com subtração. |
| Avisos e erros significativos | 1 | Os casos 08 e 09 identificam a chamada inválida. Os casos 16 e 17 geram avisos localizados e executam até o fim. |

## Do fonte à instrução

1. A CLI e o botão **Compilar** usam `compile_source`. O serviço verifica a entrada léxica e guarda os pares de ação e token que o parser SLR reduz. O semântico consome essa sequência em ordem de declaração. O gerador recebe as mesmas ações após a validação.
2. O símbolo de função contém nome, posição, escopo de declaração, escopo do corpo, retorno e parâmetros ordenados. Cada parâmetro tem tipo, posição ordinal, escopo, origem e, para vetores, forma e dimensão. A posição de cada uso aponta para o símbolo resolvido.
3. A IR `Routine` associa esse símbolo ao rótulo, às ações do corpo e ao código emitido. As ações 10 a 15 delimitam a definição e a assinatura. As ações 25 e 26 abrem o contexto de chamada e acumulam argumentos. A ação 27 produz uma `Expr` com o símbolo de destino, posição da chamada, tipo resultante e tupla ordenada das expressões. A ação 28 emite a chamada como comando e descarta o valor de retorno.
4. As ações 18 e 19 representam, respectivamente, retorno sem valor e retorno com a expressão produzida pelas reduções precedentes. O gerador usa o mesmo emissor para expressões, índices e condições que nas etapas anteriores. O retorno sai imediatamente mesmo dentro de um bloco ou do corpo de um laço.

O scanner utilizado pela IDE é `LexicoRuntime.py`. A especificação versionada é `Analisador_Sintatico_Semantica.vgls`. A implementação reutiliza os marcadores, o scanner, o parser e as tabelas existentes.

## Convenção de chamada

| Momento | Operação |
| --- | --- |
| Entrada | `_INICIO` executa comandos e inicializações globais em ordem. Segue-se `main`, quando presente. `HLT` encerra esse fluxo antes das demais definições. |
| Identidade | Um contador comum produz rótulos distintos para rotinas e controle de fluxo. O número identifica inclusive nomes que diferem apenas em maiúsculas. Dados, constantes e temporários têm prefixos próprios. |
| Avaliação | O chamador avalia argumentos da esquerda para a direita. Guarda cada escalar em um temporário privado. Para um vetor seguido de uma expressão com chamada, guarda também uma cópia dos elementos antes do possível efeito colateral. |
| Transferência | Com os valores prontos, o chamador preenche os endereços dos parâmetros na ordem da assinatura. `CALL destino` empilha o endereço da próxima instrução e altera o PC. |
| Dentro da rotina | Cada declaração tem endereço próprio em `.data`. A rotina lê e escreve diretamente seus formais. As declarações locais da sub-rotina começam com armazenamento zerado a cada execução e executam seus inicializadores. O aviso de leitura sem inicialização garantida continua ativo. |
| Preservação | Cada rotina possui seu conjunto reutilizável de temporários. Operandos vivos e índices de destinos são salvos antes de avaliar uma subexpressão que pode modificar ACC ou `$indr`. Globais acessados pelo nome continuam compartilhados. |
| Saída | A expressão de `return` deixa o valor em ACC. `RETURN` recupera o PC empilhado e preserva ACC. O chamador pode consumir o valor imediatamente ou guardá-lo antes de avaliar o próximo operando. O fim de um procedimento também emite `RETURN`. |

Em `dobro(dobro(5))`, a chamada interna termina antes de preencher o parâmetro externo. Em `somar(dobro(2), dobro(3))`, o primeiro resultado fica no temporário do chamador durante a segunda chamada. Em `a[i] = f(x)`, o endereço efetivo usa o índice salvo antes da chamada.

Por exemplo, `int constante() { return 42; }` seguido por `print(constante());` em `main` produz o seguinte trecho. A listagem completa inclui a reserva mínima aceita pelo montador na seção de dados. [Fonte](../exemplos_subrotinas/01_constante.src) e [assembly exportado](../exemplos_subrotinas/01_constante.asm).

```asm
L2_main:
    CALL L1_constante
    STO $out_port
    HLT 0
L1_constante:
    LDI 42
    RETURN
```

A ajuda instalada em `Help/InstrucoesBip.html` descreve a pilha de endereços de retorno. A convenção usa apenas instruções disponíveis no BIP IV. A simulação confirmou a preservação de ACC e o retorno ao PC correto. [Descrição da arquitetura pela UNIVALI](https://biblioteca.univali.br/pergamumweb/vinculos/pdf/Paulo%20Viniccius%20Vieira2013.pdf).

## Tipos, vetores e limites

- **Tipos.** A semântica admite igualdade de tipos e ampliação de `int` para `float` ou `double`, e de `float` para `double`. `bool`, `char` e `string` exigem o tipo compatível já previsto na linguagem. Os argumentos são posicionais. O BIP executa assinaturas com `int`, `bool` e retorno `void`. Os demais tipos produzem diagnóstico de geração após passar pela análise de tipos, quando compatíveis.
- **Vetores.** Tanto `int v[3]` quanto `int v[]` têm área própria, assim como seus equivalentes booleanos. O laço de cópia usa `LDV` e `STOV`. Um formal de tamanho fixo exige essa dimensão e o mesmo tipo de elemento. Para `[]`, o gerador reserva a maior dimensão que pode chegar à rotina e passa o comprimento efetivo em uma célula separada. Encaminhar o formal a outra função copia exatamente os elementos da chamada atual. Duas posições que recebem o mesmo vetor também recebem cópias independentes.
- **Dimensão e índices.** A dimensão das declarações de armazenamento e dos formais explicitamente dimensionados precisa ser constante no alvo. A análise também verifica dimensões conhecidas ao encaminhar um formal aberto a um fixo. Os índices dinâmicos devem ficar dentro do comprimento efetivo, como na etapa anterior. O assembly não inclui verificação dinâmica de limites de índice.
- **Visibilidade e recursão.** Um identificador deve estar declarado no ponto da chamada. A assinatura já existe dentro da própria definição, mas a geração rejeita chamadas recursivas porque uma segunda ativação sobrescreveria o armazenamento da primeira. Um ciclo indireto exigiria uma chamada antecipada, rejeitada pelo semântico. Chamadas consecutivas e chamadas da mesma função dentro da lista de argumentos são executáveis.
- **Profundidade e memória.** Uma cadeia ativa contém no máximo uma ativação de cada sub-rotina. A profundidade depende do encadeamento de chamadas do programa. O registro de execução informa o máximo observado em cada exemplo. O gerador limita a RAM a 1.024 palavras e o programa a 2.048 instruções, incluindo cópias e temporários. A avaliação não mediu capacidade de pilha em hardware físico.
- **Aritmética.** Inteiros são palavras com sinal de 16 bits. O emissor normaliza somas, subtrações, negações e deslocamentos à esquerda para que o ACC de 32 bits da implementação do Bipide entregue o mesmo valor. O deslocamento lógico à direita mascara os bits de sinal. Multiplicação, divisão e resto em expressões executáveis continuam fora do subconjunto.
- **Entrada e retorno.** A política de entrada aceita `void main()` ou `int main()`, sem parâmetros e com encerramento implícito, `return;` em void ou `return 0;` em int. Chamadas explícitas a `main` geram erro. Nas demais funções com resultado, a análise acompanha os caminhos de saída de condicionais e laços e rejeita o fim alcançável sem valor. A prova é conservadora para condições calculadas. Procedimentos só admitem retorno sem expressão.

## Diagnósticos e integração com a IDE

O serviço apresenta a primeira falha com linha e coluna quando a origem é conhecida. Em chamadas, o diagnóstico pode identificar quantidade esperada e recebida, nome e posição do formal, tipo ou dimensão incompatível. O caso 08 localiza `somar` na linha 6, coluna 21. O caso 09 localiza `inexistente` na linha 2, coluna 21. Um procedimento usado como valor, um retorno incompatível e uma função com caminho sem retorno também impedem a geração.

O campo `kind` preserva a API anterior para o sucesso das análises. Uma limitação do alvo preenche `codegen_error` e deixa `assembly` vazio. A IDE destaca o erro de geração e desabilita cópia e exportação. Uma nova compilação reconstrói símbolos, rótulos e temporários, e uma edição invalida o assembly anterior. Avisos de uso ou inicialização permanecem visíveis e permitem a exportação.

## Programas entregues e resultados

Cada nome na tabela identifica um arquivo `.src` no diretório de exemplos. Cada linha com saída numérica também tem um `.asm` homônimo, recompilado pela CLI e executado no Bipide. [Abrir exemplos](../exemplos_subrotinas/).

| Programa | Saídas completas ou diagnóstico |
| --- | --- |
| 01_constante | 42 |
| 02_copia | 10, 100 |
| 03_expressao | 30 |
| 04_chamada_entre_funcoes | 25 |
| 05_condicional | 20 |
| 06_laco | 10 |
| 07_chamada_aninhada | 10 |
| 08_quantidade | Erro semântico. A função espera 2 argumentos e recebeu 1. |
| 09_inexistente | Erro semântico. A rotina `inexistente` não existe no escopo. |
| 10_procedimento | 10 |
| 11_vetores | 30, 99, 5, 2, 119 |
| 12_retorno_antecipado | 3, −1 |
| 13_booleanos | 1, 0, 0, 1, 8, 42 |
| 14_limites | −32768, 32767, −32767 |
| 15_ordem | 15, −15, 43, 20 |
| 16_chamadas_em_laco | 10, 10, 10. Aviso sobre a rotina não utilizada. |
| 17_locais | 12, 0. Dois avisos de leitura sem inicialização garantida. |

## Validação e reprodução

| Execução | Resultado |
| --- | --- |
| Linha de base da revisão atual, antes das alterações | 77 testes aprovados, incluindo Tkinter |
| Suíte final | 98 testes aprovados, zero falhas, erros ou testes ignorados |
| Cobertura acrescentada | 20 métodos para sub-rotinas e 1 teste de interface, além dos subcasos de cada método |
| Bipide 3.0 instalado em `D:\Bipide` | 15 montagens e execuções aprovadas, HLT e pilha vazia em todas, 5 células finais conferidas nos casos 02 e 11 |

O número histórico de 247 testes pertence à quarta etapa. Nesta revisão, dois testes antigos esperavam rejeição de qualquer chamada. Foram atualizados para o comportamento da sexta etapa. O teste de recurso não suportado ainda verifica rejeição de multiplicação envolvendo uma chamada.

```console
python -m unittest discover -v
python -m unittest tests.test_subrotinas -v
python gerar_asm.py exemplos_subrotinas/02_copia.src
```

```powershell
powershell -NoProfile -STA -ExecutionPolicy Bypass -File tests/run_bipide.ps1 -BipidePath D:\Bipide
```

O roteiro reutiliza o driver do histórico do projeto. Ele monta o ASM com `BIP.dll`, passa pelo compilador da aba Assembly de `Bipide.exe`, carrega o mapa resolvido por `Classes.dll` e seleciona o processador 4 em `ucBipI.dll`. A cada passo busca a próxima instrução no PC do simulador. A própria DLL calcula flags, desvios e retornos. O roteiro compara cada escrita na porta, inclusive repetições, verifica a memória indicada no manifesto e limita a execução a 100.000 passos. O JSON registra os hashes das DLLs, saídas, passos e profundidade.

Os testes Python também executam os exemplos com `tests/bip_machine.py`. Os programas adicionais embutidos nos testes usam somente esse modelo, incluindo chamadas na condição e no incremento do `for`, entrada usada no índice, símbolos que diferem por maiúsculas, três argumentos com efeitos colaterais e dois formais recebendo o mesmo vetor. Os casos de erro exercitam diretamente o serviço. O teste Tkinter usa a aba Assembly, a área de transferência e um arquivo exportado reais.

Para uma demonstração manual, abra `02_copia.src` na IDE, pressione F9, consulte a tabela de símbolos e salve o ASM. Abra o arquivo em um documento **Assembly** no Bipide, selecione **BIP IV** e avance por instrução. Observe as cópias, o PC em `CALL` e `RETURN`, as escritas 10 e 100 em `$out_port` e o encerramento em `HLT`. Os cliques e a aparência das animações do Bipide ficam para essa demonstração manual.

## Arquivos da entrega

| Arquivos modificados | Finalidade |
| --- | --- |
| `Analisador_Sintatico/Semantico.py` | Símbolos, referências, compatibilidade posicional e vetorial, caminhos de retorno e diagnósticos. |
| `ide/compiler_service.py` | Reaproveitamento das ações do SLR e localização de falhas do gerador. |
| `ide/bip_codegen.py` | IR de rotinas e chamadas, áreas privadas, cópia vetorial, rótulos, retornos e limites reais do alvo. |
| `ide/app.py` | Apresentação de falhas de geração como erro na interface existente. |
| `tests/bip_machine.py` | Pilha de endereços de retorno no modelo auxiliar. |
| `tests/test_bip_codegen.py`, `tests/test_compiler_service.py` | Expectativas de regressão para chamadas agora executáveis. |
| `tests/test_app.py` | Exportação, invalidação e recompilação de programa com função. |
| `README.md` | Entrada para a sexta etapa, comandos atuais e preservação da descrição histórica. |

Os novos arquivos são `tests/test_subrotinas.py`, `tests/run_bipide.ps1` (recuperado e adaptado), este relatório, `docs/validacao_subrotinas.json` e `exemplos_subrotinas/casos.json`, junto dos 17 fontes e 15 listagens enumerados acima.
