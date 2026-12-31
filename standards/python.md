# Python coding standards

This document is part of the GeniusDevAgent standards package; `coding-standards.md` is the entry point and holds the loading and precedence rules. Its source is the Python Coding Standards page of the GNUS.AI Software Engineering Handbook at https://docs.gnus.ai/technical-information/software-engineering-handbook/python-coding-standards/. The page carries no revision number or date; this document reflects the page as read on 2026-12-24, the UTC date that `manifest.json` records. The page governs where this document and the page differ.

The page extends the SuperGenius C++ Coding Standards to Python source files (for example gnus-poc/, tooling and test harnesses). The §1.1 General Principles apply unchanged: maintainability first, think of the reader, be explicit, minimize scope. The level-2 headings below carry the page's section numbers, and each rule's `source` names the section it comes from.

The classifications are identical to the C++ standard's, in the page's words. Required rules must be followed (enforced by ruff + mypy, which play the roles of clang-format and clang-tidy); a deviation from a Required rule needs team-lead approval. Recommended rules should be followed unless there is a compelling reason to deviate.

## 1. Comments and docstrings

### PY-001 · Module and public docstrings

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=none` `manual=Read every module for a top-of-file docstring and every public class, function and module for a Google-style docstring whose size matches the function's size and complexity` `source=python:1` `exceptions=team-lead`

Required: Every module shall have a top-of-file docstring stating its purpose (the analogue of the §2.1 top-of-file comment). All public classes, functions, and modules shall have docstrings (Google style). Comment size should match the function's size and complexity.

### PY-002 · Comment placement

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=none` `manual=Read for # single-line comments and for block comments on their own line at the same indentation level as the code they describe` `source=python:1` `exceptions=team-lead`

Required: Use `#` single-line comments for inline comments. Block comments sit on their own line, at the same indentation level as the code they describe.

## 2. Code layout

### PY-003 · Indentation

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=ruff format:all` `manual=Confirm the check ran clean on the whole file` `source=python:2` `exceptions=team-lead`

Required: Indentation is 4 spaces. Never tabs (PEP 8; enforced by `ruff format`).

### PY-004 · Line length

`origin=handbook` `classification=Recommended` `applies=Python` `severity=Warning` `check=none` `manual=Read for lines over 100 columns; the C++ limit of 120 is acceptable where the team prefers consistency with C++` `source=python:2` `exceptions=compelling-reason`

Recommended: Lines should not exceed 100 columns (the C++ limit of 120 is acceptable where the team prefers consistency with C++).

### PY-005 · One statement per line

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=none` `manual=Read for two statements on one line and for two declarations on one line` `source=python:2` `exceptions=team-lead`

Required: One statement per line. Each declaration on a new line.

### PY-006 · Breaking long lines

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=none` `manual=Read for backslash continuations, for continuation lines indented at or before the current indent column, and for conditional expressions wrapped before their logical operators` `source=python:2` `exceptions=team-lead`

Required: Break long lines inside parentheses, brackets, or braces rather than with backslash continuations. Indent the continuation past the current indent column. Wrap conditional expressions after the logical operators.

### PY-007 · Blank lines

`origin=handbook` `classification=Recommended` `applies=Python` `severity=Warning` `check=none` `manual=Read the blank lines between top-level definitions, between method definitions and inside function bodies` `source=python:2` `exceptions=compelling-reason`

Recommended: Two blank lines between top-level definitions, one between method definitions. At most one blank line within a function body.

## 3. Naming conventions

### PY-008 · Naming conventions

`origin=handbook` `classification=Required+Recommended` `applies=Python` `severity=Warning` `check=ruff check:naming` `manual=Read names against the table; ruff check does not cover verb-noun function names, the is_ or has_ prefixes, UPPER_CASE enum members or Hungarian notation` `source=python:3` `exceptions=team-lead,compelling-reason`

The page's naming table; the Enforced column is the classification of each row:

| Entity | Case | Example | Enforced |
| --- | --- | --- | --- |
| Modules / packages | snake_case | sgfp4_format.py | Required |
| Classes / Exceptions | PascalCase | QuadtreeEncoder | Required |
| Functions / methods | snake_case, verb-noun | decode_v2() | Required |
| Variables / parameters | snake_case | leaf_index | Required |
| Compile-time constants | UPPER_CASE | SPLIT_MAP_BYTES | Required |
| Enum types | PascalCase | class CodeMode(IntEnum) | Required |
| Enum members | UPPER_CASE | FP4_AFFINE | Recommended |
| Non-public members | single leading `_` | _build_split_map | Required |

Required: No Hungarian notation or type prefixes.

Recommended: Boolean-returning functions start with `is_` or `has_` (the analogue of §4.6). Factory functions start with `create_`; teardown functions with `destroy_`.

### PY-009 · Wire-format and protocol magic numbers

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=none` `manual=Search for literal masks, shifts and sizes outside the dedicated constants module; confirm each magic number is named exactly once there and imported by every producer and consumer of the format` `source=python:3` `exceptions=team-lead`

Required: Wire-format and protocol "magic numbers" shall be named exactly once in a dedicated constants module (the analogue of §4.5 avoid-magic-numbers), imported by every producer and consumer of the format. Do not duplicate literal masks, shifts, or sizes across files.

## 4. Language usage

### PY-010 · Enums for closed sets

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=none` `manual=Read every closed set of values for an enum.Enum or enum.IntEnum; bare integer constants with a comment are a finding` `source=python:4` `exceptions=team-lead`

Required: Use `enum.Enum` / `enum.IntEnum` for closed sets of values. Bare integer constants with a comment are not an enum (analogue of §5.9 enum class).

### PY-011 · Explicit conditional expressions

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=none` `manual=Read every non-boolean condition for an explicit comparison: None with is or is not, bit flags with != 0, and no truthiness of objects whose falsy value is ambiguous` `source=python:4` `exceptions=team-lead`

Required: All non-boolean conditional expressions shall be explicit (analogue of §5.12). Test `None` with `is` / `is not`; test bit flags with `!= 0`; do not rely on truthiness of objects whose falsy value is ambiguous.

The page's example:

```python
if flags & RESERVED_MASK != 0:   # correct
if flags & RESERVED_MASK:        # incorrect
if node is None:                 # correct
if not node:                     # incorrect
```

### PY-012 · No mutable default arguments

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=none` `manual=Read every def for a list, dict or set literal as a default value; Optional[...] = None initialized in the body is the correct form` `source=python:4` `exceptions=team-lead`

Required: No mutable default arguments (`def f(items=[])`). Use `Optional[...] = None` and initialize in the body.

### PY-013 · Context managers for resources

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=none` `manual=Read every file, socket and lock acquisition for a with statement; a __del__ method that releases them is a finding` `source=python:4` `exceptions=team-lead`

Required: Acquire resources with context managers (`with`) — the RAII analogue. Files, sockets, and locks shall not rely on `__del__`.

### PY-014 · Type hints on public signatures

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=none` `manual=Read public function signatures for type hints, which mypy does not require by default` `source=python:4` `exceptions=team-lead`

Required: Type hints on all public function signatures. The same labelled line also requires a clean `mypy` pass. That sentence is `PY-033`, so that an exception to one does not silence the other.

### PY-015 · pathlib, f-strings and dataclasses

`origin=handbook` `classification=Recommended` `applies=Python` `severity=Warning` `check=none` `manual=Read for os.path string manipulation where pathlib.Path fits, for % or .format() where an f-string fits, and for hand-written data carriers that could be dataclasses` `source=python:4` `exceptions=compelling-reason`

Recommended: Prefer `pathlib.Path` over `os.path` string manipulation. Prefer f-strings over `%` or `.format()`. Prefer dataclasses for simple data carriers.

### PY-016 · No closure hacks

`origin=handbook` `classification=Recommended` `applies=Python` `severity=Warning` `check=none` `manual=Read for single-element list closure hacks such as idx = [0]; nonlocal or class state is the correct form` `source=python:4` `exceptions=compelling-reason`

Recommended: Use `nonlocal` / class state instead of single-element list closure hacks (`idx = [0]`).

### PY-017 · Loop discipline

`origin=handbook` `classification=Recommended` `applies=Python` `severity=Warning` `check=none` `manual=Read loops for break or continue and for loops that count down` `source=python:4` `exceptions=compelling-reason`

Recommended: Minimize `break` / `continue` in loops, as in §5.13. Count loops ascending.

## 5. Class design

### PY-018 · Data members are not public

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=none` `manual=Read every class for a public data member; a single leading underscore with access through a method or @property is the correct form` `source=python:5` `exceptions=team-lead`

Required: Data members shall not be public (§6.1 analogue): prefix with `_`; expose behavior through methods or `@property`.

### PY-019 · Composition over inheritance

`origin=handbook` `classification=Recommended` `applies=Python` `severity=Warning` `check=none` `manual=Read class hierarchies for inheritance where composition fits, and interfaces for abc.ABC` `source=python:5` `exceptions=compelling-reason`

Recommended: Prefer composition over inheritance (§6.4 applies unchanged). Use `abc.ABC` for interfaces.

### PY-020 · Documented public surface and __all__

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=none` `manual=Read every class docstring for its public surface and every package __init__.py that re-exports for an __all__ definition` `source=python:5` `exceptions=team-lead`

Required: A class's public surface shall be documented in its docstring; `__all__` shall be defined in package `__init__.py` files that re-export.

## 6. Error handling

### PY-021 · Specific exception types, never bare except

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=none` `manual=Read every raise for a specific exception type and every except clause for a bare except: or an except Exception that neither re-raises nor wraps; read each package for its small custom exception hierarchy` `source=python:6` `exceptions=team-lead`

Required: Raise specific exception types, never bare `except:` and never `except Exception` without re-raising or wrapping. Define a small custom exception hierarchy per package (e.g. `SGFP4FormatError(ValueError)`).

### PY-022 · assert documents invariants only

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=none` `manual=Read every assert for input validation or error handling, which is a finding because assert is stripped under python -O` `source=python:6` `exceptions=team-lead`

Required: `assert` documents invariants only (§7.2 analogue). Never use `assert` for input validation or error handling — it is stripped under `python -O`.

### PY-023 · Document raised exceptions

`origin=handbook` `classification=Recommended` `applies=Python` `severity=Warning` `check=none` `manual=Read function docstrings for the exceptions the function raises` `source=python:6` `exceptions=compelling-reason`

Recommended: Functions should document raised exceptions in their docstrings.

## 7. Module and file layout

### PY-024 · Import order

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=ruff check:isort` `manual=Confirm the check ran clean on the whole file` `source=python:7` `exceptions=team-lead`

Required: Import order: (1) standard library, (2) third-party, (3) project-local (the analogue of §8.3; enforced by ruff isort rules).

### PY-025 · No circular imports

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=none` `manual=Read the package's imports for a cycle, and shared constants and types for a leaf module that imports nothing from the package` `source=python:7` `exceptions=team-lead`

Required: No circular imports. Shared constants/types live in a leaf module (e.g. `*_format.py`) that imports nothing from the package.

### PY-026 · Main guard

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=none` `manual=Read every executable module for the if __name__ == "__main__": guard around its executable code` `source=python:7` `exceptions=team-lead`

Required: Executable module code guarded by `if __name__ == "__main__":`.

### PY-027 · Function size

`origin=handbook` `classification=Recommended` `applies=Python` `severity=Warning` `check=none` `manual=Read functions longer than approximately 100 lines and functions with nested logic that a helper would flatten` `source=python:7` `exceptions=compelling-reason`

Recommended: Functions should fit within approximately 100 lines (§8.4 applies unchanged). Extract helpers rather than nesting logic.

### PY-028 · No monkey-patching

`origin=handbook` `classification=Recommended` `applies=Python` `severity=Warning` `check=none` `manual=Read for assignments to another module's objects at runtime` `source=python:7` `exceptions=compelling-reason`

Recommended: Avoid monkey-patching and runtime modification of other modules' objects.

## 8. Platform abstraction

### PY-029 · Platform abstraction

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=none` `manual=Read source files for sys.platform checks; each platform difference belongs in the single platform_utils module` `source=python:8` `exceptions=team-lead`

Required: No scattered `sys.platform` checks in source files (§10 analogue). Isolate platform differences in a single `platform_utils` module.

## 9. Testing

### PY-030 · New logic ships with pytest tests

`origin=handbook` `classification=Required` `applies=Python,tests` `severity=Warning` `check=none` `manual=Read the change for pytest tests that cover its new logic` `source=python:9` `exceptions=team-lead`

Required: New logic ships with pytest tests in the same change.

### PY-031 · Deterministic tests and golden vectors

`origin=handbook` `classification=Recommended` `applies=Python,tests` `severity=Warning` `check=none` `manual=Read tests for seeded RNGs and, in binary-format code, for hand-constructed golden vectors rather than only round-trip self-consistency checks` `source=python:9` `exceptions=compelling-reason`

Recommended: Tests use seeded RNGs (`np.random.default_rng(seed)`) for determinism. Binary-format code shall include hand-constructed golden vectors, not only round-trip self-consistency checks.

## 10. Tooling

### PY-032 · Run the tooling before committing

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=none` `manual=Confirm ruff format, ruff check, mypy and the tests each ran clean on the whole change` `source=python:10` `exceptions=team-lead`

Required. The page states this as an unlabelled duty, "Before committing, always", and marks the mypy row of its table "Required checks must pass clean": before committing, always format, lint, type-check, and run tests (§12.3 applies unchanged). The page's tooling table names the tools:

| C++ tool | Python analogue | Purpose |
| --- | --- | --- |
| clang-format | `ruff format` (or `black`) | Layout enforcement |
| clang-tidy | `ruff check` | Static analysis, naming, import order |
| — | `mypy` | Type checking (Required checks must pass clean) |

### PY-033 · A clean mypy pass on new code

`origin=handbook` `classification=Required` `applies=Python` `severity=Warning` `check=mypy:all` `manual=Confirm mypy, or the equivalent the project uses, ran clean on the new code, or that the check is recorded as not run` `source=python:4,python:10` `exceptions=team-lead`

Required: `mypy` (or equivalent) must pass on new code. The page states this on the same labelled line as the type hints (`PY-014`) and repeats it in the tooling table above, where the mypy row is marked that Required checks must pass clean.

## Source coverage

| Source section | Requirement lines | Rules |
| --- | --- | --- |
| 1 | 3 required | PY-001, PY-002 |
| 2 | 3 required, 2 recommended | PY-003, PY-004, PY-005, PY-006, PY-007 |
| 3 | 2 required, 1 recommended | PY-008, PY-009 |
| 4 | 5 required, 3 recommended | PY-010, PY-011, PY-012, PY-013, PY-014, PY-015, PY-016, PY-017, PY-033 |
| 5 | 2 required, 1 recommended | PY-018, PY-019, PY-020 |
| 6 | 2 required, 1 recommended | PY-021, PY-022, PY-023 |
| 7 | 3 required, 2 recommended | PY-024, PY-025, PY-026, PY-027, PY-028 |
| 8 | 1 required | PY-029 |
| 9 | 1 required, 1 recommended | PY-030, PY-031 |
| 10 | none | PY-032, PY-033 |
