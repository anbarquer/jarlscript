import io
from pathlib import Path

import pytest

import jarl

PROGRAMS = sorted((Path(__file__).parent / "programs").glob("*.jarl"))


# An optional x.in next to x.jarl is fed to the program as standard input.
@pytest.mark.parametrize("program", PROGRAMS, ids=lambda p: p.stem)
def test_program_output(program, capsys, monkeypatch):
    stdin = program.with_suffix(".in")
    monkeypatch.setattr("sys.stdin", io.StringIO(stdin.read_text(encoding="utf-8") if stdin.exists() else ""))
    assert jarl.main([str(program)]) == 0
    assert capsys.readouterr().out == program.with_suffix(".out").read_text(encoding="utf-8")


@pytest.mark.parametrize("source", [
    "al ataquer\njarl &&\nhasta luego lucas\n",   # missing operand
    "al ataquer\n(jarl\nhasta luego lucas\n",     # unclosed parenthesis
    "Al ataquer\njarl\nhasta luego lucas\n",      # keywords are case-sensitive
    "al ataquer\njarl\n",                         # missing end
    "al ataquer jarl hasta luego lucas\n",        # statements need their own line
])
def test_syntax_error_prints_a_joke(source, capsys):
    assert jarl.run(source) == 1
    err = capsys.readouterr().err
    assert "Error de sintaxis" in err
    assert err.strip().splitlines()[-1] in [j.strip() for j in jarl.JOKES]


def test_crlf_source(capsys):
    assert jarl.run("al ataquer\r\njarl\r\nhasta luego lucas\r\n") == 0
    assert capsys.readouterr().out == "jarl\n"


@pytest.mark.parametrize("expression, error", [
    ("1 / 0", "DivisionPorCerorl en la línea 3"),
    ("1 % 0", "DivisionPorCerorl en la línea 3"),
    ("1.5 / 0.0", "DivisionPorCerorl en la línea 3"),
    ("1 + jarl", "TipoPecador en la línea 3"),
    ("-cobarde", "TipoPecador en la línea 3"),
    ("!1", "TipoPecador en la línea 3"),
    ("jarl && 1", "TipoPecador en la línea 3"),
])
def test_runtime_error_prints_a_joke(expression, error, capsys):
    assert jarl.run(f"al ataquer\n1\n{expression}\nhasta luego lucas\n") == 1
    out, err = capsys.readouterr()
    assert out == "1\n"  # lines before the error still ran
    assert err.startswith(error)
    assert err.strip().splitlines()[-1] in [j.strip() for j in jarl.JOKES]


@pytest.mark.parametrize("lines, error", [
    ("y", "VariableCobarde en la línea 3"),
    ("y = 1", "VariableCobarde en la línea 3"),
    ("y++", "VariableCobarde en la línea 3"),
    ("fistro x = 2", "VariableRepetidorl en la línea 3"),
    ("x = jarl\nx++", "TipoPecador en la línea 4"),
    ("x--\nx == jarl", "TipoPecador en la línea 4"),
    ("jarl < cobarde", "TipoPecador en la línea 3"),
])
def test_variable_and_comparison_errors(lines, error, capsys):
    assert jarl.run(f"al ataquer\nfistro x = 1\n{lines}\nhasta luego lucas\n") == 1
    assert capsys.readouterr().err.startswith(error)


@pytest.mark.parametrize("statement", [
    "1 < 2 < 3",          # comparisons don't chain
    "fistro jarl = 1",    # keywords aren't names
    "fistro x = y = 1",   # assignment isn't an expression
    "1 + x++",            # ++ is a statement
    "x--1",               # -- is decrement, write x - -1
    "2--3",               # same: write 2 - -3
])
def test_iteration_3_syntax_errors(statement, capsys):
    assert jarl.run(f"al ataquer\nfistro x = 1\n{statement}\nhasta luego lucas\n") == 1
    assert "Error de sintaxis" in capsys.readouterr().err


@pytest.mark.parametrize("expression, error", [
    ("'a' == 1", "TipoPecador"),
    ("'a' < 1", "TipoPecador"),
    ("'a' * 2", "TipoPecador"),
    ("1 - 'a'", "TipoPecador"),
    ("-'a'", "TipoPecador"),
    ("entero('3.5')", "TipoPecador"),
    ("entero(jarl)", "TipoPecador"),
    ("decimal('1e3')", "TipoPecador"),
    ("booleano(1)", "TipoPecador"),
    ("booleano('si')", "TipoPecador"),
    ("reemplazar('a', 1, 'b')", "TipoPecador"),
    ("entero(1, 2)", "TipoPecador"),
    ("texto()", "TipoPecador"),
    ("fistrar(1)", "PecadorDesconocido"),
])
def test_string_and_builtin_errors(expression, error, capsys):
    assert jarl.run(f"al ataquer\n{expression}\nhasta luego lucas\n") == 1
    assert capsys.readouterr().err.startswith(f"{error} en la línea 2")


@pytest.mark.parametrize("expression", [
    "'abc",          # unclosed string
    "'a\\tb'",       # only \' \\ and \n are escapes
    "\"abc\"",       # strings use single quotes
])
def test_string_syntax_errors(expression, capsys):
    assert jarl.run(f"al ataquer\n{expression}\nhasta luego lucas\n") == 1
    assert "Error de sintaxis" in capsys.readouterr().err


@pytest.mark.parametrize("statement", [
    "1 + ¿comor?:",                                # input needs parentheses inside an expression
    "¿comor? :",                                   # keywords are written exactly
    "te habla un hombre malo de la pradera:",      # print needs an expression
    "te habla un hombre malo  de la pradera: 1",   # one space between words
])
def test_io_syntax_errors(statement, capsys):
    assert jarl.run(f"al ataquer\n{statement}\nhasta luego lucas\n") == 1
    assert "Error de sintaxis" in capsys.readouterr().err


@pytest.mark.parametrize("expression", [
    "{{1}}",          # no sets inside sets
    "{[1]}",          # no lists inside sets
    "{1} + 1",
    "1 * {1}",
    "{1} / {1}",
    "-{1}",
    "{1} ^ 1",
    "1 ^ 2",          # ^ is only for sets
    "{1} < {2}",      # sets don't order
    "{1} == 1",
    "entero({1})",
])
def test_set_errors(expression, capsys):
    assert jarl.run(f"al ataquer\n{expression}\nhasta luego lucas\n") == 1
    assert capsys.readouterr().err.startswith("TipoPecador en la línea 2")


def test_set_trailing_comma_is_a_syntax_error(capsys):
    assert jarl.run("al ataquer\n{1,}\nhasta luego lucas\n") == 1
    assert "Error de sintaxis" in capsys.readouterr().err


@pytest.mark.parametrize("lines, error", [
    ("[1][1]", "IndiceFistro en la línea 2"),
    ("[1][-1]", "IndiceFistro en la línea 2"),     # no negative indexes
    ("[][0]", "IndiceFistro en la línea 2"),
    ("fistro l = [1]\nl[5] = 2", "IndiceFistro en la línea 3"),
    ("borrar([1], 3)", "IndiceFistro en la línea 2"),
    ("minimo([])", "IndiceFistro en la línea 2"),
    ("[1][jarl]", "TipoPecador en la línea 2"),
    ("[1][0.0]", "TipoPecador en la línea 2"),
    ("'abc'[0]", "TipoPecador en la línea 2"),     # only lists index
    ("[1] < [2]", "TipoPecador en la línea 2"),
    ("[1] == 1", "TipoPecador en la línea 2"),
    ("[1] + 1", "TipoPecador en la línea 2"),
    ("longitud('abc')", "TipoPecador en la línea 2"),
    ("minimo([1, 'a'])", "TipoPecador en la línea 2"),
    ("maximo([jarl])", "TipoPecador en la línea 2"),
    ("fistro x = borrar([1], 0)", "TipoPecador en la línea 2"),   # borrar returns nothing
])
def test_list_errors(lines, error, capsys):
    assert jarl.run(f"al ataquer\n{lines}\nhasta luego lucas\n") == 1
    assert capsys.readouterr().err.startswith(error)


@pytest.mark.parametrize("statement", ["[1,]", "fistro l = [1]\nl[0]++"])
def test_list_syntax_errors(statement, capsys):
    assert jarl.run(f"al ataquer\n{statement}\nhasta luego lucas\n") == 1
    assert "Error de sintaxis" in capsys.readouterr().err


def test_list_that_contains_itself(capsys):
    assert jarl.run("al ataquer\nfistro l = [1]\nl[0] = l\nl\nhasta luego lucas\n") == 1
    assert capsys.readouterr().err.startswith("Error: recursión infinita")


TRY = "te das cuen\nal ataquer\n1 / 0\nhasta luego lucas\n"


def handler(name, body="'x'"):
    return f"no puedor {name}:\nal ataquer\n{body}\nhasta luego lucas\n".replace("no puedor :", "no puedor:")


@pytest.mark.parametrize("code, error", [
    (TRY + handler("TipoPecador"), "DivisionPorCerorl en la línea 4"),         # not caught
    (TRY + handler("", "[][0]"), "IndiceFistro en la línea 8"),                # error inside the handler
    (TRY + handler("DivisionPorCerorll"), "Error en la línea 6: la excepción 'DivisionPorCerorll' no existe"),
    (TRY + handler("") + handler("TipoPecador"), "Error en la línea 6: no puedor sin nombre"),
])
def test_try_errors(code, error, capsys):
    assert jarl.run(f"al ataquer\n{code}hasta luego lucas\n") == 1
    err = capsys.readouterr().err
    assert err.startswith(error)
    assert err.strip().splitlines()[-1] in [j.strip() for j in jarl.JOKES]


def test_unknown_handler_is_found_before_running(capsys):
    assert jarl.run(f"al ataquer\n'antes'\n{TRY}{handler('Nada')}hasta luego lucas\n") == 1
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize("code", [
    TRY,                                                     # te das cuen needs a no puedor
    handler(""),                                             # no puedor needs a te das cuen
    "te das cuen\n1 / 0\n" + handler(""),                    # the body needs its own block
    TRY + handler("jarl"),                                   # keywords aren't exception names
])
def test_try_syntax_errors(code, capsys):
    assert jarl.run(f"al ataquer\n{code}hasta luego lucas\n") == 1
    assert "Error de sintaxis" in capsys.readouterr().err


def test_try_with_crlf_and_blank_lines(capsys):
    source = "al ataquer\r\n" + TRY.replace("\n", "\r\n") + "\r\n  " + handler("", "'ok'").replace("\n", "\r\n") + "hasta luego lucas"
    assert jarl.run(source) == 0
    assert capsys.readouterr().out == "ok\n"
