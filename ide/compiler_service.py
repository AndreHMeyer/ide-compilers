"""Integração com o WebGALS, sem dependência da interface gráfica."""

from dataclasses import dataclass, field, replace
from pathlib import Path
import sys
from typing import Literal
from ide.bip_codegen import BipGenerator, CodeGenerationError


# Os arquivos exportados usam imports absolutos entre si. O caminho temporário
# preserva esses imports sem deixar Token.py sombrear o módulo padrão token.
_GENERATED_DIR = str(Path(__file__).resolve().parent.parent / "Analisador_Sintatico")
sys.path.insert(0, _GENERATED_DIR)
try:
    from Errors import AnalysisError, LexicalError, SyntacticError, SemanticError
    from LexicoRuntime import Lexico
    from Semantico import Semantico
    from Sintatico import Sintatico
finally:
    sys.path.remove(_GENERATED_DIR)


@dataclass(frozen=True)
class CompilationResult:
    kind: Literal["success", "empty", "lexical_error", "syntactic_error", "semantic_error", "unexpected_error"]
    message: str
    line: int | None = None
    column: int | None = None
    symbols: list[dict] = field(default_factory=list)
    warnings: list[dict] = field(default_factory=list)
    assembly: str = ""
    codegen_error: str | None = None


def position_to_line_column(source: str, position: int) -> tuple[int, int] | None:
    """Converte o índice do WebGALS em linha/coluna (base 1).

    A coluna conta caracteres, incluindo cada tabulação como um caractere.
    Posições ausentes ou fora da entrada não recebem uma localização inventada.
    """
    if not 0 <= position <= len(source):
        return None
    line = source.count("\n", 0, position) + 1
    column = position - source.rfind("\n", 0, position)
    return line, column


def _analysis_error(
    source: str,
    error: AnalysisError,
    kind: Literal["lexical_error", "syntactic_error"],
    label: str,
    detail: str,
) -> CompilationResult:
    location = position_to_line_column(source, error.position)
    line, column = location if location else (None, None)
    heading = label
    if location:
        heading += f" na linha {line}, coluna {column}"
    return CompilationResult(kind, f"{heading}:\n{detail}", line, column)


def compile_source(source: str) -> CompilationResult:
    """Executa o scanner e parser exportados, com as ações semânticas da gramática."""
    if not source.strip():
        return CompilationResult("empty", "Nenhum código-fonte informado.")
    semantic = Semantico()
    parser = None
    try:
        # Valida toda a entrada lexical antes das verificações de escopo/tipos.
        scanner = Lexico(source)
        while scanner.next_token() is not None:
            pass
        parser = Sintatico()
        class SyntaxOnly:
            def execute_action(self, action, token):
                pass
        parser.parse(Lexico(source), SyntaxOnly())
        parser.parse(Lexico(source), semantic)
        result = CompilationResult("success", "Compilação realizada com sucesso.")
    except LexicalError as error:
        result = _analysis_error(source, error, "lexical_error", "Erro léxico", error.message)
    except SyntacticError as error:
        token = parser.current_token if parser is not None else None
        detail = "Fim do código-fonte inesperado." if token is None or token.lexeme == "$" else f"Token inesperado: {token.lexeme!r}."
        detail += f"\nMensagem do WebGALS: {error.message}."
        result = _analysis_error(source, error, "syntactic_error", "Erro sintático", detail)
    except SemanticError as error:
        result = _analysis_error(source, error, "semantic_error", "Erro semântico", error.message)
    except Exception as error:
        result = CompilationResult("unexpected_error", f"Erro inesperado: {type(error).__name__}: {error}")
    if result.kind == "success":
        generator = BipGenerator(semantic)
        try:
            Sintatico().parse(Lexico(source), generator)
            result = replace(result, assembly=generator.assembly())
            # main é chamada automaticamente pelo ponto de entrada do ASM.
            if generator.main is not None:
                generator.main.used = True
                semantic.warnings = [w for w in semantic.warnings
                                     if not (w['position'] == generator.main.position
                                             and 'declarado e não usado' in w['message'])]
        except CodeGenerationError as error:
            location = position_to_line_column(source, error.position)
            where = f" (linha {location[0]}, coluna {location[1]})" if location else ""
            result = replace(result, codegen_error=error.message,
                             message="Análise semântica concluída. Assembly não gerado."
                                     + where + "\n" + error.message)
        except Exception as error:
            result = replace(result, codegen_error=str(error),
                             message=f"Análise semântica concluída. Falha na geração: {type(error).__name__}: {error}")
    warnings = []
    for warning in semantic.warnings:
        location = position_to_line_column(source, warning['position'])
        line, column = location if location else (None, None)
        warnings.append(dict(warning, line=line, column=column))
    message = result.message
    if warnings:
        message += f"\n\nAvisos ({len(warnings)}):"
        for warning in warnings:
            where = f"Linha {warning['line']}, coluna {warning['column']}: " if warning['line'] else ""
            message += "\n• " + where + warning['message']
    return replace(result, message=message, symbols=semantic.table_rows(), warnings=warnings)
