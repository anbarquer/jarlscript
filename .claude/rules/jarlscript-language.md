# JarlScript: the language

The full design, syntax and roadmap is `docs/draft.txt`, imported here:

@../../docs/draft.txt

## Status

- **Done:** iteration 1 (booleans), 2 (calculator), 3 (variables, `++`, `--`, comparisons), 4 (strings) 5 (input/output), 6 (sets), 7 (lists) and 8 (try/catch). Iterations 4 and 5 were swapped so input has strings to return.
- **Next:** iteration 9 (loops).
- When you write JarlScript for a user, use only features that are implemented. Otherwise say which iteration brings the feature.
- The draft's examples are not runnable as written:
  - Drop the `>>>` prefix; it is only how the draft displays code.
  - Drop `//` comments until iteration 11.

## Keywords

| Keyword | Meaning | Iteration | Implemented |
|---|---|---|---|
| `al ataquer` / `hasta luego lucas` | Start and end of the program, and of every block | 1 | Program and `te das cuen` blocks |
| `jarl` / `cobarde` | true / false | 1 | Yes |
| `&&`, `\|\|`, `!` | and, or, not | 1 | Yes |
| `+ - * / %`, unary `-` | Arithmetic | 2 | Yes |
| `fistro x = valor`, `x = valor` | Declare, reassign a variable | 3 | Yes |
| `x++`, `x--` | Increment, decrement | 3 | Yes |
| `== != < > <= >=` | Comparisons | 3 | Yes |
| `'texto'` | String literal | 4 | Yes |
| `{1, 2}`, `+ * - ^` on sets | Set literal; union, intersection, difference, symmetric difference | 6 | Yes |
| `[1, 2]`, `l[i]`, `l[i] = x`, `+` | List literal, index, update, concat | 7 | Yes |
| `longitud() minimo() maximo() borrar()` | List built-ins | 7 | Yes |
| `entero() decimal() texto() booleano() reemplazar()` | Built-in functions | 4 | Yes |
| `te habla un hombre malo de la pradera: expr` | Print | 5 | Yes |
| `¿comor?: 'prompt'` | Read input as text; the prompt is optional | 5 | Yes |
| `te das cuen` / `no puedor Nombre:` / `no puedor:` | try / catch / catch-all | 8 | Yes |
| `a güan: init, a peich: condición, agromenauer: paso` | for loop | 9 | No |
| `a can de mor: condición` | while loop | 9 | No |
| `cuidadin: condición` / `no puede se` | if / else | 10 | No |
| `//` | Comment | 11 | No |
| `pecador nombre(a, b)` | Declare a function | 12 | No |
| `quietor expr` | Return from a function | 12 | No |

- Multi-word keywords need exactly one space between their words. `al  ataquer`, with two spaces, is a syntax error.
- Keywords are case-sensitive: `Al ataquer` is a syntax error, and `Jarl` is just a variable name (`VariableCobarde` if undeclared).
- `a güan` has a `ü`. Source files are UTF-8.

## Quirks not spelled out in the draft

- **Program shape:**
  - The program starts with `al ataquer` and ends with `hasta luego lucas`, each on its own line.
  - One statement per line, no `;`.
  - Statements: `fistro x = expr`, `x = expr`, `x++`, `x--`, or a bare expression.
  - An expression can't span lines, not even inside parentheses.
  - Blank lines, indentation, CRLF line endings and a missing final newline are all fine.
  - An empty program (just `al ataquer` and `hasta luego lucas`) is valid and prints nothing.
- **Output:** `te habla un hombre malo de la pradera: expr` prints its value, and so does a line that is just an expression.
  - Booleans print as `jarl` and `cobarde`.
  - Numbers print the way Python prints them (`3.5`, `4.0`, `-5`).
- **Precedence**, from loosest to tightest:
  1. `||`
  2. `&&`
  3. `!`
  4. `==`, `!=`, `<`, `>`, `<=`, `>=` (they don't chain: `1 < 2 < 3` is a syntax error)
  5. `+`, `-`, `^`
  6. `*`, `/`, `%`
  7. unary `-`
  8. indexing `l[i]` (so `-l[0]` is `-(l[0])`)
  9. `( )`

  `!` is looser than comparisons and arithmetic:
  - `!1 + 2` means `!(1 + 2)`, which raises `TipoPecador`.
  - `!1 == 2` means `!(1 == 2)`, which gives `jarl`.
  - `! jarl && cobarde` means `(!jarl) && cobarde`.
- **Numbers:**
  - `/` always returns a decimal: `8 / 2` gives `4.0`.
  - `%` follows Python's rule: `-7 % 3` gives `2`.
  - Literals are digits with an optional `.digits`. `.5`, `1.` and `1e3` are syntax errors.
  - Leading zeros are allowed: `007` gives `7`.
  - A negative number is unary minus applied to a literal: `2 - -3` gives `5`.
  - `--` is always the decrement token: `2--3` and `x--1` are syntax errors. Write `2 - -3` or `-(-4)`.
- **Variables:**
  - Names are letters (Unicode allowed, so `año` works), digits and `_`, not starting with a digit.
  - Keywords are reserved (`fistro jarl = 1` is a syntax error), but names that only contain one are fine: `jarlito`, `hasta`, `al`, `Jarl`.
  - `fistro x` when `x` exists raises `VariableRepetidorl`. Reading, assigning or `++`/`--` on an undeclared variable raises `VariableCobarde`.
  - A variable can change type: `x = jarl` after `fistro x = 1` is fine.
  - `x++` and `x--` are statements, not expressions, and only accept numbers. `2.5` stays a decimal: `x++` gives `3.5`.
- **Comparisons:**
  - `==` and `!=` compare numbers with numbers (`1 == 1.0` is `jarl`) and booleans with booleans. `1 == jarl` raises `TipoPecador`.
  - `<`, `>`, `<=`, `>=` accept two numbers or two texts (alphabetical, Python's order: `'Z' < 'a'`).
  - Texts compare only with texts: `'1' == 1` raises `TipoPecador`.
- **Strings:**
  - Single quotes only. Escapes are `\'`, `\\` and `\n`; any other `\` is a syntax error. A string can't span lines.
  - A bare text line prints without quotes.
  - `+` with a text on either side concatenates, printing the other side as it prints: `1 + 2 + 'a'` gives `3a`, `'a' + 1 + 2` gives `a12`.
  - Text `-` text removes every occurrence. Any other operator on a text raises `TipoPecador`.
- **Input:**
  - `¿comor?:` is written exactly like that, no spaces inside. The prompt is optional and prints as is, with no newline added: write `'Nombre: '`, not `'Nombre'`.
  - The prompt takes the whole expression after it, so input is an expression only at the top: `fistro n = ¿comor?: 'a' + 'b'` asks with `ab`. Inside a bigger expression use parentheses or a call: `entero(¿comor?: 'Edad: ') + 1`. `1 + ¿comor?:` is a syntax error.
  - It returns the line without its newline. At the end of the input it returns `''`.
- **Sets:**
  - `{1, 2, 3}`, `{}` empty. No trailing comma: `{1,}` is a syntax error.
  - `+` union, `*` intersection, `-` difference, `^` symmetric difference. `^` only accepts two sets: `1 ^ 2` raises `TipoPecador`.
  - A set and a non-set in `+ - *` raise `TipoPecador`, except `+` with a text, which concatenates: `'a' + {1}` gives `a{1}`.
  - Elements: numbers, texts and booleans, mixed. `{1, jarl}` has two elements (stored as `(kind, value)` pairs inside, because Python merges `True` and `1`). `{1, 1.0}` has one, and keeps the first.
  - Sets in sets raise `TipoPecador`. Sets compare with `==` and `!=`; `<` and friends raise `TipoPecador`.
  - They print sorted: booleans (`cobarde` first), then numbers, then texts in quotes with escapes: `{cobarde, jarl, 1, 'a', 'it\'s'}`.
- **Lists:**
  - `[1, 'a', jarl]`, `[]` empty, no trailing comma. They hold anything, lists and sets included, but can't go inside a set.
  - Indexes start at 0 and must be `entero`. Negative or out of range raises `IndiceFistro`. Only lists index: `'abc'[0]` raises `TipoPecador`.
  - `l[i] = x` updates, nested too: `m[1][0] = 99`. `l[0]++` is a syntax error; `++` only works on variables.
  - Lists are shared like Python's: `fistro b = a` then `b[0] = 9` changes `a`.
  - `==` and `!=` go element by element and respect kinds: `[1] == [jarl]` is `cobarde`, `[1] == [1.0]` is `jarl`. `<` on lists raises `TipoPecador`.
  - `+` concatenates two lists into a new one. They print with texts in quotes: `[1, 'a', [2]]`.
  - A list that contains itself (`l[0] = l`) can't be printed or compared: `run()` prints `Error: recursión infinita...` with no line number.
- **Try/catch:**
  - `te das cuen` on its own line, then a block. Then one or more handlers: `no puedor Nombre:` on its own line, then a block. The draft's example without a block for the body is a syntax error.
  - Handlers are checked in order. A bare `no puedor:` catches anything and must be the last one.
  - Before the program runs, every handler name is checked: an unknown one, or a bare `no puedor:` that isn't last, prints `Error en la línea N: ...` with a joke, and nothing runs.
  - An exception no handler catches goes on up with its original line. One raised inside a handler too.
  - Blocks share the program's variables: what ran in the body before the error stays done.
  - The handler can't read the error's message.
  - The `Error: recursión infinita` of a list that contains itself isn't a JarlScript exception and can't be caught.
  - `no puedor` where no handler fits gets a syntax error that points at the end of the line before it.
- **Built-in functions:**
  - `entero(x)`, `decimal(x)`, `texto(x)`, `booleano(x)`, `reemplazar(texto, viejo, nuevo)`, `longitud(l)`, `minimo(l)`, `maximo(l)`, `borrar(l, i)`.
  - `longitud` only accepts lists. `minimo`/`maximo` need a non-empty list (else `IndiceFistro`) of only numbers or only texts (else `TipoPecador`).
  - `borrar(l, i)` changes `l` and returns nothing. A call that returns nothing is only allowed as a statement of its own, and prints nothing; using its value raises `TipoPecador`.
  - `entero` accepts numbers (truncating: `entero(-3.9)` gives `-3`) and texts like `'-42'`. `decimal` also accepts `'2.5'`. No spaces, `+` or exponents in the text.
  - `booleano` accepts booleans and the texts `'jarl'` and `'cobarde'`. Booleans are not numbers, so `entero(jarl)` and `booleano(1)` fail.
  - A failed conversion or a wrong argument count raises `TipoPecador`. An unknown function raises `PecadorDesconocido`.
  - Function names aren't reserved: `fistro entero = 5` then `entero(entero)` works.
- **Strong typing:**
  - Arithmetic only accepts `entero` and `decimal`. Booleans are not numbers, so `1 + jarl` raises `TipoPecador`.
  - `&&`, `||` and `!` only accept booleans.
  - `&&` and `||` stop early, so `cobarde && 1` returns `cobarde` without checking the right side, but `1 && jarl` raises `TipoPecador`.
- **Type names in messages:** `entero`, `decimal`, `booleano`, `texto`, `conjunto`, `lista`. Messages use the article: `un entero`, `una lista`.
- **Errors:** messages are in Spanish. Every error prints a random joke from `docs/jokes.txt` on its last line, and the program exits with code 1.
  - A syntax error prints `Error de sintaxis en la línea N, columna M:`, then the offending line with a caret under the spot.
  - A runtime error prints `<NombreExcepción> en la línea N: <mensaje>`.
  - Lines before a runtime error have already printed their output.
- **Exceptions:**
  - Implemented so far: `DivisionPorCerorl` (`/` or `%` by zero), `TipoPecador`, `VariableCobarde` (undeclared variable), `VariableRepetidorl` (declared twice; not in the original draft), `PecadorDesconocido` (unknown function) and `IndiceFistro` (bad list index). All of the draft's exceptions exist now.
  - All of them can be caught with `te das cuen` / `no puedor`.

## Open decisions

Ask the user about these before implementing the iteration that needs them. Don't decide for them.

- None right now.
