"""JarlScript interpreter. Usage: uv run jarl.py fichero.jarl"""

import operator
import random
import re
import sys
from pathlib import Path

from lark import Lark, UnexpectedInput
from lark.visitors import Interpreter

parser = Lark.open("jarl.lark", rel_to=__file__, parser="lalr", lexer="basic", propagate_positions=True)
JOKES = (Path(__file__).parent / "docs" / "jokes.txt").read_text(encoding="utf-8").splitlines()


class JarlError(Exception):
    def __init__(self, tree, message):
        super().__init__(message)
        self.line = tree.meta.line


class DivisionPorCerorl(JarlError):
    pass


class TipoPecador(JarlError):
    pass


class VariableCobarde(JarlError):
    pass


class VariableRepetidorl(JarlError):
    pass


class PecadorDesconocido(JarlError):
    pass


class IndiceFistro(JarlError):
    pass


def type_name(value):
    return {bool: "booleano", int: "entero", float: "decimal", str: "texto", set: "conjunto", list: "lista"}[type(value)]


# The type with its article, for messages: "un entero", "una lista".
def a(value):
    return ("una " if type(value) is list else "un ") + type_name(value)


# Comparisons need both sides of the same kind: entero and decimal are both numbers.
def kind(value):
    return "número" if type(value) in (int, float) else type_name(value)


# Set elements are stored as (kind, value), because Python's {1, True} has one element.
# 1 and 1.0 share a kind, so {1, 1.0} has one element, as 1 == 1.0.
def element(tree, value):
    if type(value) in (set, list):
        raise TipoPecador(tree, f"un conjunto solo puede contener números, textos y booleanos, no {a(value)}")
    return kind(value), value


# Equality that respects kinds all the way down: [1] == [jarl] is cobarde, not an error.
def same(left, right):
    if kind(left) != kind(right):
        return False
    if type(left) is list:
        return len(left) == len(right) and all(map(same, left, right))
    return left == right


def position(tree, items, index):
    if type(items) is not list:
        raise TipoPecador(tree, f"solo se pueden indexar listas, no {a(items)}")
    if type(index) is not int:
        raise TipoPecador(tree, f"el índice tiene que ser un entero, no {a(index)}")
    if not 0 <= index < len(items):
        raise IndiceFistro(tree, f"no hay índice {index}, la lista tiene longitud {len(items)}")
    return index


def expect_number(tree, value):
    # bool is a subclass of int in Python, so check the exact type.
    if type(value) not in (int, float):
        raise TipoPecador(tree, f"se esperaba un número, no {a(value)}")
    return value


def conversion_error(tree, value, target):
    what = f"el texto '{value}'" if type(value) is str else f"{a(value)}"
    return TipoPecador(tree, f"no se puede convertir {what} a {target}")


def entero(tree, value):
    if type(value) in (int, float):
        return int(value)  # truncates towards zero
    if type(value) is str and re.fullmatch(r"-?[0-9]+", value):
        return int(value)
    raise conversion_error(tree, value, "entero")


def decimal(tree, value):
    if type(value) in (int, float):
        return float(value)
    if type(value) is str and re.fullmatch(r"-?[0-9]+(\.[0-9]+)?", value):
        return float(value)
    raise conversion_error(tree, value, "decimal")


def texto(tree, value):
    return show(value)


def booleano(tree, value):
    if type(value) is bool:
        return value
    if value in ("jarl", "cobarde"):
        return value == "jarl"
    raise conversion_error(tree, value, "booleano")


def reemplazar(tree, text, old, new):
    if not all(type(arg) is str for arg in (text, old, new)):
        raise TipoPecador(tree, "reemplazar() solo acepta textos")
    return text.replace(old, new)


def expect_list(tree, value, function):
    if type(value) is not list:
        raise TipoPecador(tree, f"{function}() necesita una lista, no {a(value)}")
    return value


def longitud(tree, items):
    return len(expect_list(tree, items, "longitud"))


# minimo() and maximo() need a non-empty list of only numbers or only texts.
def extreme(tree, items, function, pick):
    items = expect_list(tree, items, function)
    if not items:
        raise IndiceFistro(tree, f"{function}() necesita una lista con elementos")
    kinds = {kind(item) for item in items}
    if len(kinds) != 1 or kinds - {"número", "texto"}:
        raise TipoPecador(tree, f"{function}() necesita una lista solo de números o solo de textos")
    return pick(items)


def minimo(tree, items):
    return extreme(tree, items, "minimo", min)


def maximo(tree, items):
    return extreme(tree, items, "maximo", max)


# Changes the list in place and returns nothing.
def borrar(tree, items, index):
    del items[position(tree, expect_list(tree, items, "borrar"), index)]


BUILTINS = {f.__name__: f for f in (entero, decimal, texto, booleano, reemplazar, longitud, minimo, maximo, borrar)}

ESCAPES = {"n": "\n", "'": "'", "\\": "\\"}


def show(value):
    if isinstance(value, bool):
        return "jarl" if value else "cobarde"
    if type(value) is set:
        # Sorted, so the output doesn't depend on Python's set order.
        return "{" + ", ".join(show_element(value) for _, value in sorted(value)) + "}"
    if type(value) is list:
        return "[" + ", ".join(map(show_element, value)) + "]"
    return str(value)


# Texts inside a set or list print the way they are written in code.
def show_element(value):
    if type(value) is str:
        return "'" + value.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n") + "'"
    return show(value)


class Evaluator(Interpreter):
    def __init__(self):
        self.variables = {}

    def start(self, tree):
        self.visit(tree.children[0])

    # Blocks don't make a new scope: there is one set of variables.
    def block(self, tree):
        for statement in tree.children:
            self.visit(statement)

    def try_(self, tree):
        body, *handlers = tree.children
        try:
            self.visit(body)
        except JarlError as error:
            for handler in handlers:
                _, name, block = handler.children
                if name is None or name == type(error).__name__:
                    self.visit(block)
                    return
            raise

    # A bare expression statement prints its value. A call that returns nothing,
    # like borrar(l, 0), is only allowed here, and prints nothing.
    def print_(self, tree):
        node = tree.children[0]
        value = self.call(node, statement=True) if node.data == "call" else self.visit(node)
        if value is not None:
            print(show(value))

    def set_item(self, tree):
        items, index, value = (self.visit(child) for child in tree.children)
        items[position(tree, items, index)] = value

    def index(self, tree):
        items, index = (self.visit(child) for child in tree.children)
        return items[position(tree, items, index)]

    def list_(self, tree):
        return [self.visit(child) for child in tree.children if child is not None]

    # Input always returns text. The prompt prints as is, without a newline.
    def input(self, tree):
        prompt = tree.children[0]
        try:
            return input("" if prompt is None else show(self.visit(prompt)))
        except EOFError:
            # shortcut: end of input reads as empty text, add an error if loops need to detect it
            return ""

    def declare(self, tree):
        name, value = tree.children
        if name in self.variables:
            raise VariableRepetidorl(tree, f"la variable '{name}' ya existe, usa '{name} = ...' para cambiarla")
        self.variables[name] = self.visit(value)

    def assign(self, tree):
        name, value = tree.children
        if name not in self.variables:
            raise VariableCobarde(tree, f"la variable '{name}' no existe, declárala con 'fistro {name} = ...'")
        self.variables[name] = self.visit(value)

    def var(self, tree):
        name = tree.children[0]
        if name not in self.variables:
            raise VariableCobarde(tree, f"la variable '{name}' no existe")
        return self.variables[name]

    def incr(self, tree):
        var = tree.children[0]
        self.variables[var.children[0]] = self.numeric(tree, var) + 1

    def decr(self, tree):
        var = tree.children[0]
        self.variables[var.children[0]] = self.numeric(tree, var) - 1

    def true(self, tree):
        return True

    def false(self, tree):
        return False

    def string(self, tree):
        return re.sub(r"\\(.)", lambda m: ESCAPES[m[1]], tree.children[0][1:-1])

    def call(self, tree, statement=False):
        name, *args = tree.children
        if name not in BUILTINS:
            raise PecadorDesconocido(tree, f"la función '{name}' no existe")
        function = BUILTINS[name]
        args = [self.visit(arg) for arg in args if arg is not None]
        expected = function.__code__.co_argcount - 1
        if len(args) != expected:
            plural = "" if expected == 1 else "s"
            raise TipoPecador(tree, f"{name}() necesita {expected} argumento{plural}, no {len(args)}")
        result = function(tree, *args)
        if result is None and not statement:
            raise TipoPecador(tree, f"{name}() no devuelve ningún valor")
        return result

    def set_(self, tree):
        return {element(tree, self.visit(child)) for child in tree.children if child is not None}

    def number(self, tree):
        text = tree.children[0]
        return float(text) if "." in text else int(text)

    def boolean(self, tree, node):
        value = self.visit(node)
        if type(value) is not bool:
            raise TipoPecador(tree, f"se esperaba un booleano, no {a(value)}")
        return value

    def numeric(self, tree, node):
        return expect_number(tree, self.visit(node))

    def not_(self, tree):
        return not self.boolean(tree, tree.children[0])

    # Interpreter visits top-down, so && and || skip the right side when they can.
    def and_(self, tree):
        left, right = tree.children
        return self.boolean(tree, left) and self.boolean(tree, right)

    def or_(self, tree):
        left, right = tree.children
        return self.boolean(tree, left) or self.boolean(tree, right)

    def compare(self, tree, op, kinds):
        left, right = (self.visit(child) for child in tree.children)
        if kind(left) != kind(right):
            raise TipoPecador(tree, f"no se puede comparar {a(left)} con {a(right)}")
        if kind(left) not in kinds:
            raise TipoPecador(tree, f"los valores de tipo {type_name(left)} no se pueden ordenar")
        return op(left, right)

    # Only values of the same kind compare: 1 == jarl and 1 == '1' are TipoPecador.
    def equality(self, tree, op):
        return self.compare(tree, op, ("número", "texto", "booleano", "conjunto", "lista"))

    def eq(self, tree):
        return self.equality(tree, same)

    def ne(self, tree):
        return self.equality(tree, lambda left, right: not same(left, right))

    def order(self, tree, op):
        return self.compare(tree, op, ("número", "texto"))

    def lt(self, tree):
        return self.order(tree, operator.lt)

    def gt(self, tree):
        return self.order(tree, operator.gt)

    def le(self, tree):
        return self.order(tree, operator.le)

    def ge(self, tree):
        return self.order(tree, operator.ge)

    def neg(self, tree):
        return -self.numeric(tree, tree.children[0])

    def arithmetic(self, tree, op, left=None, right=None):
        if left is None:
            left, right = (self.visit(child) for child in tree.children)
        left, right = expect_number(tree, left), expect_number(tree, right)
        if op in (operator.truediv, operator.mod) and right == 0:
            raise DivisionPorCerorl(tree, "no se puede dividir entre cero")
        return op(left, right)

    # With a text on either side, + concatenates: 'a' + 1 gives 'a1'. Set + set is the union.
    def add(self, tree):
        left, right = (self.visit(child) for child in tree.children)
        if type(left) is str or type(right) is str:
            return show(left) + show(right)
        if type(left) is set and type(right) is set:
            return left | right
        if type(left) is list and type(right) is list:
            return left + right
        return self.arithmetic(tree, operator.add, left, right)

    # Text minus text removes every occurrence: 'hola mundo' - 'o' gives 'hla mund'.
    # Set minus set is the difference.
    def sub(self, tree):
        left, right = (self.visit(child) for child in tree.children)
        if type(left) is str and type(right) is str:
            return left.replace(right, "")
        if type(left) is set and type(right) is set:
            return left - right
        return self.arithmetic(tree, operator.sub, left, right)

    # Set ^ set is the symmetric difference. ^ means nothing else.
    def xor(self, tree):
        left, right = (self.visit(child) for child in tree.children)
        if type(left) is not set or type(right) is not set:
            raise TipoPecador(tree, f"^ solo acepta conjuntos, no {a(left)} y {a(right)}")
        return left ^ right

    # Set * set is the intersection.
    def mul(self, tree):
        left, right = (self.visit(child) for child in tree.children)
        if type(left) is set and type(right) is set:
            return left & right
        return self.arithmetic(tree, operator.mul, left, right)

    def div(self, tree):
        return self.arithmetic(tree, operator.truediv)

    def mod(self, tree):
        return self.arithmetic(tree, operator.mod)


def joke():
    return random.choice(JOKES).strip()


# Checked before the program runs, so a typo in a handler doesn't wait for an error to show up.
def check_handlers(tree):
    names = {cls.__name__ for cls in JarlError.__subclasses__()}
    for try_ in tree.find_data("try_"):
        handlers = try_.children[1:]
        for position, (keyword, name, _) in enumerate(handler.children for handler in handlers):
            if name is None and position != len(handlers) - 1:
                return f"Error en la línea {keyword.end_line}: no puedor sin nombre tiene que ser el último"
            if name is not None and name not in names:
                return f"Error en la línea {name.line}: la excepción '{name}' no existe"


def run(source):
    try:
        tree = parser.parse(source)
    except UnexpectedInput as e:
        print(f"Error de sintaxis en la línea {e.line}, columna {e.column}:", file=sys.stderr)
        print(e.get_context(source), file=sys.stderr)
        print(joke(), file=sys.stderr)
        return 1
    if problem := check_handlers(tree):
        print(problem, file=sys.stderr)
        print(joke(), file=sys.stderr)
        return 1
    try:
        Evaluator().visit(tree)
    except JarlError as e:
        print(f"{type(e).__name__} en la línea {e.line}: {e}", file=sys.stderr)
        print(joke(), file=sys.stderr)
        return 1
    # A list that contains itself can't be printed or compared.
    except RecursionError:
        print("Error: recursión infinita, ¿una lista que se contiene a sí misma?", file=sys.stderr)
        print(joke(), file=sys.stderr)
        return 1
    return 0


def main(argv):
    if len(argv) != 1:
        print("Uso: uv run jarl.py fichero.jarl", file=sys.stderr)
        return 2
    return run(Path(argv[0]).read_text(encoding="utf-8"))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
