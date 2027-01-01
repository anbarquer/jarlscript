# JarlScript: development

- **Tools:** use uv for everything:
  - Run a program: `uv run jarl.py fichero.jarl`
  - Run the tests: `uv run pytest`
  - Add a dependency: `uv add <pkg>`, or `uv add --dev <pkg>` for test tools.
- **Files:**
  - `jarl.lark`: the grammar. Lark, LALR parser.
  - `jarl.py`: the interpreter. A Lark `Interpreter` that walks the syntax tree top-down.
  - `docs/jokes.txt`: read at runtime, so the file must stay where it is.
- **Tests:** each `tests/programs/x.jarl` has a matching `x.out` with its expected output (and an optional `x.in` fed as standard input), and `tests/test_programs.py` picks them up automatically. Error cases are parametrized in the same test file.

## Adding a feature

1. **Grammar:** add the rule to `jarl.lark`. Name the result with `-> alias`, and add a precedence layer with `?rule` so single-child nodes collapse. Keywords are string literals in the grammar, so they are case-sensitive and use exactly one space. The lexer is `basic`, so a multi-word keyword whose first word could be a name (`hasta luego lucas`, `te habla ...`) needs its own terminal with priority 2, like `_END.2`, or `NAME` takes the first word.
   - A keyword that continues a statement on a later line, like `no puedor` after a `te das cuen` block, can't follow plain `_NL+`: LALR sees a newline and can't tell it from the end of the statement. Make the keyword's terminal swallow the newlines before it, like `NO_PUEDOR.2: /(\r?\n[ \t]*)+no puedor/`. `no puede se` will need the same.
2. **Evaluator:** add a method with the alias name to `Evaluator` in `jarl.py`. It receives the tree, and evaluates children with `self.visit(child)`.
   - Check operand types with `self.numeric(tree, child)` / `self.boolean(tree, child)`, or a new helper in the same style.
   - Extend `type_name` when you add a type.
   - For a new runtime error, subclass `JarlError` with the name from the draft and raise it with the tree: `raise VariableCobarde(tree, "mensaje en español")`. The tree gives the line number, and `run()` prints the joke.
3. **Tests:**
   - Add `tests/programs/<feature>.jarl` with a matching `.out`. The `.out` file must end with a newline.
   - Add error cases to the parametrized tests in `tests/test_programs.py`.
   - Run `uv run pytest`. Every test must pass before you call the iteration done.
4. **Docs:** update `docs/draft.txt` with anything decided along the way. It uses CRLF line endings, so keep them.
5. **Rules:** update the "Status", "Keywords" and "Quirks" sections of `.claude/rules/jarlscript-language.md`, and `CLAUDE.md` if commands or files changed.

## Conventions

- Messages printed by the interpreter are in Spanish. Code, comments and docs are in English.
- Use Python's own types for JarlScript values (`bool`, `int`, `float`, later `str`, `set`, `list`). `bool` is a subclass of `int`, so check types with `type(x) is ...`, never `isinstance`.
- Commit only when the user asks.
