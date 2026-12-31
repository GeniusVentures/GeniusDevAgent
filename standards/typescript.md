# TypeScript coding standards

This document is part of the GeniusDevAgent standards package; `coding-standards.md` is the entry point. It restates the SuperGenius TypeScript Coding Standards, Revision 1.0 (July 2026), published at https://docs.gnus.ai/technical-information/software-engineering-handbook/typescript-coding-standards/, as rules TS-001 onward. The page covers TypeScript 5.x / ECMAScript 2022+ codebases: SuperGenius TypeScript and JavaScript source files (frontends, Node services, tooling), so every code rule here applies to TypeScript and JavaScript. The page governs where this document and the page differ.

The page classifies every rule one of two ways. Required is mandatory: deviations must be approved by the team lead. Recommended should be followed unless there is a compelling reason to deviate. Each rule's `classification` key carries the page's label or, where the page states a sentence without a label in mandatory words such as shall, require or always, the package's reading of that wording as Required, and its `exceptions` key names the approval a deviation needs.

## 1. Scope

### TS-001 · Required rules are mandatory

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Confirm that each deviation from a Required rule carries team-lead approval` `source=typescript:1` `exceptions=team-lead`

Required rules are mandatory. Deviations must be approved by the team lead. Required rules should pass clean under the eslint check. The automated enforcement configuration lives in eslint.config.js, .prettierrc, and tsconfig.json at the repository root; section 12 states how the tools are run.

### TS-002 · Recommended rules are followed unless there is a compelling reason

`origin=handbook` `classification=Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Confirm that each deviation from a Recommended rule states a compelling reason` `source=typescript:1` `exceptions=compelling-reason`

Recommended rules should be followed unless there is a compelling reason to deviate. Under the eslint check, warnings on Recommended rules may exist.

## 1.1 General Principles

### TS-003 · General principles

`origin=handbook` `classification=Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read the code for clarity, simplicity, explicitness, consistency and minimal scope` `source=typescript:1.1` `exceptions=compelling-reason`

The page gives this section no Required or Recommended label; it is recorded here as Recommended. The primary goal is maintainability. Other considerations, in priority order: correctness, readability, consistency, clarity, portability, simplicity, and finally efficiency. When in doubt, strive for clarity first, then efficiency. Think of the reader. Keep it simple. Break down complexity. Be explicit — avoid implicit or obscure language features. Be consistent. Minimize scope, both logical and visual.

## 2. Comments

## 2.1 File Comments

### TS-004 · File comments

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read the top of every source file for a TSDoc or JSDoc file comment` `source=typescript:2.1` `exceptions=team-lead`

Every source file shall have a top-of-file comment. Use TSDoc/JSDoc-compatible format, for example:

```
/**
 * @fileoverview Brief description of the file's purpose.
 * @author Jane Smith
 */
```

## 2.2 Function and Interface Comments

### TS-005 · TSDoc on exported functions, classes, interfaces and type aliases

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read every exported function, class, interface and type alias for a TSDoc comment` `source=typescript:2.2` `exceptions=team-lead`

All exported functions, classes, interfaces, and type aliases shall have TSDoc comments. The comment size should match the function's size and complexity.

The page's example:

```
/**
 * Attaches a rendering window to the context.
 * @param rendWin The window to attach.
 * @returns false on failure.
 */
attachRenderWindow(rendWin: RenderWindow): boolean;
```

### TS-006 · Inline, block and trailing comments

`origin=handbook` `classification=Required+Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read comment form: // for inline comments, block comments at the code's indentation, trailing comments only for annotations, and workarounds tied to an issue or spec` `source=typescript:2.2` `exceptions=team-lead,compelling-reason`

Required: Use `//` single-line comments for inline comments.

Recommended: Prefer block comments (on their own line) over trailing comments. Use trailing comments only for special annotations (e.g. `// eslint-disable-next-line`, `// istanbul ignore next`).

Required: Block comments are at the same indentation level as the code they describe.

Recommended: Document workarounds and non-obvious decisions with a linked issue or spec reference, not folklore.

## 3. Code Layout

## 3.1 Braces

### TS-007 · Brace placement

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=prettier:bracketSameLine` `manual=none` `source=typescript:3.1` `exceptions=team-lead`

Opening braces go on the same line as the statement (1TBS / K&R style). Allman braces are not used in TypeScript code. Enforced by prettier (default bracketSameLine behavior for control statements).

The page's example:

```
function doSomething(): void {
  if (x !== y) {
    y = x;
  } else {
    // ...
  }
}
```

### TS-008 · Braces on control statements

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=eslint:curly` `manual=none` `source=typescript:3.1` `exceptions=team-lead`

Always use braces on if, for, while, and do/while statements, even when the body is a single statement. `if (condition) doWork();` is incorrect; the call goes inside a block. Enforced by eslint(curly: ["error", "all"]) [Required].

### TS-009 · Arrow function bodies

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read arrow function bodies for the block and return rules` `source=typescript:3.1` `exceptions=team-lead`

Arrow function bodies that exceed one expression use a block with an explicit return; single-expression bodies omit braces and return.

## 3.2 Indentation and Spacing

### TS-010 · Indentation

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=prettier:tabWidth` `manual=none` `source=typescript:3.2` `exceptions=team-lead`

Indentation is 2 spaces. Do not use tabs. This matches the dominant TypeScript ecosystem convention; the C++ 4-space rule does not carry over. Enforced by prettier(tabWidth: 2, useTabs: false).

### TS-011 · Spacing

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read spacing around function names, keywords, binary operators and separators` `source=typescript:3.2` `exceptions=team-lead`

No space between a function name and the opening parenthesis. Single space after keywords (if, for, while, switch, catch). Balance spacing on either side of binary operators. Do not space before separators (semicolon, comma) but do space after them.

### TS-012 · Semicolons

`origin=handbook` `classification=Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=prettier:semi` `manual=none` `source=typescript:3.2` `exceptions=compelling-reason`

Use semicolons at statement ends. Be consistent — never mix styles within a file. Enforced by prettier(semi: true).

## 3.3 Column Limit

### TS-013 · Column limit

`origin=handbook` `classification=Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=prettier:printWidth` `manual=none` `source=typescript:3.3` `exceptions=compelling-reason`

Lines should not exceed 100 columns. Enforced by prettier(printWidth: 100).

## 3.4 Line Wrapping

### TS-014 · Line wrapping

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read wrapped lines: continuation lines are indented past the current indent column, conditional expressions break after the logical operators, long signatures break after a parameter comma` `source=typescript:3.4` `exceptions=team-lead`

When wrapping a line, indent the continuation past the current indent column. Wrap conditional expressions after the logical operators. Wrap long function signatures after a parameter comma, with indentation.

The page's examples:

```
if (theNameOfTheGame === aGameName &&
    theTimeBeingPlayed > aLimit) {
  // ...
}

function setValues(a1: ObjectRef, a2: ObjectRef, aName: string,
                   aValue: number): void {
  // ...
}
```

## 3.5 Declarations

### TS-015 · One declaration per line

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read declarations: each starts a new line and each line holds one statement` `source=typescript:3.5` `exceptions=team-lead`

Start each declaration on a new line. One statement per line.

### TS-016 · const, let and var

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=eslint:prefer-const,no-var` `manual=none` `source=typescript:3.5` `exceptions=team-lead`

Use const by default; let only when reassignment is required; var is never permitted. Enforced by eslint(prefer-const, no-var) [Required].

## 3.6 Switch Statements

### TS-017 · Switch statements

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=eslint:default-case,no-fallthrough` `manual=none` `source=typescript:3.6` `exceptions=team-lead`

All switch statements shall have a default case. Each non-empty case shall end with break, return, throw, or an explicit `// fallthrough` comment documenting intent. Enforced by eslint(default-case, no-fallthrough) [Required].

## 3.7 Blank Lines

### TS-018 · Blank lines

`origin=handbook` `classification=Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read blank lines around block comments, between logical sections, and for runs of more than one blank line` `source=typescript:3.7` `exceptions=compelling-reason`

Use blank lines before and after block comments and between logical sections to visually separate code chunks. At most one consecutive blank line.

## 4. Naming Conventions

## 4.1 Summary Table

### TS-019 · Naming summary

`origin=handbook` `classification=Required+Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=eslint:@typescript-eslint/naming-convention` `manual=Confirm the eslint naming-convention check ran clean; read file names, which eslint does not see` `source=typescript:4.1` `exceptions=team-lead,compelling-reason`

Name every entity in the case the page's table gives. Each row's own classification is the page's.

| Entity | Case | Example | Enforced |
| --- | --- | --- | --- |
| Classes / Interfaces / Types / Enums | PascalCase | ProcessingNode | Required |
| Enum members | UPPER_CASE | DatabaseError.NotFound | Recommended |
| Functions / methods | camelCase, verb-noun | getValue() | Required |
| Variables / parameters | camelCase | nodeId | Required |
| Compile-time constants | UPPER_CASE | MAX_RETRY_COUNT | Required |
| Module-level constants | UPPER_CASE | DEFAULT_PORT | Required |
| Files (component/class) | kebab-case | processing-node.ts | Recommended |
| Boolean variables/functions | is/has/can prefix | isReady | Recommended |

Enforced by eslint(@typescript-eslint/naming-convention) [Recommended]. Sections 4.2 to 4.6 state each row's rule.

## 4.2 Type Names

### TS-020 · Type names

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read type, class and interface names for PascalCase, for I prefixes on interfaces and for Hungarian notation or type prefixes` `source=typescript:4.2` `exceptions=team-lead`

Types, classes, and interfaces start with an uppercase letter and use PascalCase. Do not prefix interfaces with I (IUserService is incorrect; UserService is correct). No Hungarian notation or type prefixes anywhere.

## 4.3 Variables and Parameters

### TS-021 · Variable, parameter and boolean names

`origin=handbook` `classification=Required+Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read local variable and parameter names for camelCase, for identifiers that are not unique or sound alike within a function, and for boolean names that read as predicates` `source=typescript:4.3` `exceptions=team-lead,compelling-reason`

Recommended: Local variables and parameters use camelCase. (The summary table in section 4.1 marks this row Required.)

Required: Make all identifiers unique within a function. Avoid similar-sounding names within a scope.

Recommended: Boolean names read as predicates: isReady, hasError, canRetry, shouldUpdate.

## 4.4 Constants

### TS-022 · Constants and magic numbers

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read numeric and string literals for unnamed values; find each wire-format and protocol constant and confirm it is named exactly once in a dedicated constants module that every producer and consumer imports` `source=typescript:4.4` `exceptions=team-lead`

Compile-time and module constants use UPPER_CASE (the analogue of the C++ k prefix rule). Do not use magic numbers; wire-format and protocol constants shall be named exactly once in a dedicated constants module, imported by every producer and consumer of the format.

```
export const MAX_RETRY_COUNT = 3;
export const PUBLIC_KEY_SIZE = 32;
```

## 4.5 Functions and Methods

### TS-023 · Function and method names

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read function and method names for camelCase verb-noun form and for the accessor, mutator and factory verbs` `source=typescript:4.5` `exceptions=team-lead`

Functions and methods use camelCase with a verb-noun pattern: getName, isEmpty, createThread, destroyThread. Accessor/mutator/factory verb conventions match the C++ standard: get*/set* pairs, is*/has* for booleans, create*/destroy* for factories.

## 4.6 Spelling and Clarity

### TS-024 · Spelling and abbreviations

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read identifiers for correct English spelling and for abbreviations outside well-known domain terms` `source=typescript:4.6` `exceptions=team-lead`

Use correct English spelling. Avoid abbreviations except for well-known domain terms.

## 5. Language Usage

## 5.1 Strictness

### TS-025 · Strict mode

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript,build` `severity=Warning` `check=none` `manual=Read tsconfig.json for strict: true and every new file for a local or global override of a strict flag` `source=typescript:5.1` `exceptions=team-lead`

strict: true in tsconfig.json. No new file may disable strict flags (strictNullChecks, noImplicitAny, etc.) locally or globally.

### TS-026 · No any, narrow unknown, justified suppressions

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=eslint:@typescript-eslint/no-explicit-any` `manual=Confirm the eslint no-explicit-any check ran clean on the whole file; read every @ts-ignore and @ts-expect-error for a comment explaining why and a linked issue` `source=typescript:5.1` `exceptions=team-lead`

any is not permitted in new code. Use unknown and narrow explicitly. `// @ts-ignore` and `// @ts-expect-error` require a comment explaining why and a linked issue. Enforced by eslint(@typescript-eslint/no-explicit-any) [Required].

## 5.2 Initialization

### TS-027 · Initialization and readonly

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read declarations for initializers and non-reassigned class members and object properties for readonly` `source=typescript:5.2` `exceptions=team-lead`

All variables must be initialized at the point of declaration (the analogue of the C++ init rule). Use readonly on class members and object properties that are not reassigned (the analogue of C++ const correctness).

## 5.3 Null and Undefined

### TS-028 · Null, undefined and equality

`origin=handbook` `classification=Required+Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=eslint:eqeqeq` `manual=Confirm the eslint eqeqeq check ran clean on the whole file; read for == null and for ?. and ?? where a value may be 0, "" or false` `source=typescript:5.3` `exceptions=team-lead,compelling-reason`

Required: Use undefined for absent values; reserve null for interoperability with APIs that require it. Never use ==/!=; always ===/!==. The only tolerated loose comparison is == null where both null and undefined are meant — prefer explicit `x === null || x === undefined`. Enforced by eslint(eqeqeq: ["error", "always"]) [Required].

Recommended: Prefer optional chaining (?.) and nullish coalescing (??) over && chains and || defaults when the value may be 0, "", or false.

## 5.4 Casts and Type Assertions

### TS-029 · Type assertions

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=eslint:@typescript-eslint/consistent-type-assertions` `manual=Confirm the eslint consistent-type-assertions check ran clean; read every as for a comment justifying the invariant and confirm there is no double assertion` `source=typescript:5.4` `exceptions=team-lead`

Avoid type assertions (as T). When unavoidable (e.g. after narrowing the compiler cannot follow), add a comment justifying the invariant. Double assertions (as unknown as T) are effectively never permitted. Enforced by eslint(@typescript-eslint/consistent-type-assertions) [Recommended].

## 5.5 Immutability and const Correctness

### TS-030 · Parameter reassignment and immutable patterns

`origin=handbook` `classification=Required+Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=eslint:no-param-reassign` `manual=Confirm the eslint no-param-reassign check ran clean on the whole file; read public signatures for Readonly where mutation by callers would be a bug` `source=typescript:5.5` `exceptions=team-lead,compelling-reason`

Required: Function parameters shall not be reassigned. Enforced by eslint(no-param-reassign) [Required].

Recommended: Prefer immutable patterns: spread over mutation, Readonly<T>/ReadonlyArray<T> in public signatures where mutation by callers would be a bug.

## 5.6 Enums and Union Types

### TS-031 · Enums and union types

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read every closed value set: no numeric enums, and no bare numbers or strings with a comment standing in for an enum` `source=typescript:5.6` `exceptions=team-lead`

Prefer const objects with as const plus a union type, or string enums, over numeric enums. Closed value sets shall be explicit — bare numbers/strings with a comment are not an enum (the analogue of the C++ enum class rule).

```
export const CodeMode = { Fp4Affine: 0, T158Affine: 1 } as const;
export type CodeMode = typeof CodeMode[keyof typeof CodeMode];
```

## 5.7 Conditionals and Truthiness

### TS-032 · Explicit comparisons and positive logic

`origin=handbook` `classification=Required+Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read conditionals: non-boolean conditions compare explicitly, negative comparisons are minimized and nested ternaries are absent` `source=typescript:5.7` `exceptions=team-lead,compelling-reason`

Required: All non-boolean conditional expressions shall use an explicit comparison. Do not rely on implicit truthiness for numbers, strings, or nullable values whose falsy state is ambiguous (the analogue of the C++ implicit-bool rule). `if (count !== 0)` and `if (node !== undefined)` are correct; `if (count)` and `if (node)` for nullable objects are incorrect.

Recommended: Minimize negative comparisons; prefer positive logic. Use if/else over nested ternaries; a single simple ternary for value selection is acceptable.

## 5.8 Loops and Iteration

### TS-033 · Loops and iteration

`origin=handbook` `classification=Required+Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read loops: no for...in on arrays, break only for abnormal early exit, continue only with a comment, index loops counted ascending` `source=typescript:5.8` `exceptions=team-lead,compelling-reason`

Recommended: Prefer for...of and array methods (map, filter, reduce, find) over index loops. Count index loops ascending.

Recommended: Minimize break in loops; use it only for abnormal early exit. Use continue sparingly with a comment.

Required: Never use for...in on arrays.

## 5.9 Asynchronous Code

### TS-034 · Asynchronous code

`origin=handbook` `classification=Required+Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=eslint:@typescript-eslint/no-floating-promises,@typescript-eslint/no-misused-promises` `manual=Confirm the eslint no-floating-promises and no-misused-promises checks ran clean on the whole file; read async code for for await...of, for fire-and-forget promises marked void with a comment, and for pre-increment` `source=typescript:5.9` `exceptions=team-lead,compelling-reason`

Required: Use async/await over raw .then() chains. Every promise chain must have error handling; floating promises are not permitted. Enforced by eslint(@typescript-eslint/no-floating-promises, @typescript-eslint/no-misused-promises) [Required].

Required: In async iteration, prefer for await...of. Do not fire-and-forget promises without an explicit void operator and a comment.

Recommended: Default to pre-increment (++i) where a choice exists, matching the C++ convention.

## 5.10 Regular function vs Arrow

### TS-035 · Arrow functions and named functions

`origin=handbook` `classification=Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read top-level functions for named declarations and module-scope arrow functions for this` `source=typescript:5.10` `exceptions=compelling-reason`

Use arrow functions for callbacks and inline functions; use named function declarations for top-level functions (hoisting, stack-trace readability). Do not use this in module-scope arrow functions.

## 5.11 goto, Labels, and Obscure Features

### TS-036 · Labeled statements and obscure features

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Search the code for labeled statements, the comma operator, with and implicit globals` `source=typescript:5.11` `exceptions=team-lead`

Labeled statements (the JS goto analogue) are never permitted. The comma operator, with, and implicit globals are never permitted.

## 5.12 Floating-Point

### TS-037 · Floating-point comparison

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read every floating-point comparison for an epsilon or for integer or fixed-point representation` `source=typescript:5.12` `exceptions=team-lead`

Do not compare floating-point numbers for equality. Compare against an epsilon or use integer/fixed-point representations.

## 5.13 Globals and Side Effects

### TS-038 · No mutable module-level state

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read module scope for mutable state and for configuration or shared state imported as a mutable singleton instead of injected` `source=typescript:5.13` `exceptions=team-lead`

No mutable module-level state. Configuration and shared state are injected via constructors or parameters (dependency injection), never imported as mutable singletons.

## 6. Class Design

## 6.1 Interfaces

### TS-039 · Program to an interface; minimal class interfaces

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read module boundaries for dependencies on concrete implementations and class interfaces for members a caller does not need` `source=typescript:6.1` `exceptions=team-lead`

Program to an interface: depend on interface types (or abstract classes) at module boundaries, not concrete implementations. Keep class interfaces minimal and complete. A developer should only need the type declarations to use the class.

### TS-040 · Member accessibility and free functions

`origin=handbook` `classification=Required+Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=eslint:@typescript-eslint/explicit-member-accessibility` `manual=Confirm the eslint explicit-member-accessibility check ran clean on the whole file; read public data members for a reason and member functions for private access they do not need` `source=typescript:6.1` `exceptions=team-lead,compelling-reason`

Required: Data members shall never be public without a reason. Use private/protected and accessors. #private fields are acceptable; private (compile-time) is preferred for ecosystem compatibility. Enforced by eslint(@typescript-eslint/explicit-member-accessibility) [Required].

Required: Explicit accessibility modifiers on all class members.

Recommended: Prefer non-member, non-friend free functions over member functions when private access is not needed (matches the C++ standard).

## 6.2 Special Member Functions

### TS-041 · Lifecycle and disposal

`origin=handbook` `classification=Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read resource-owning classes for explicit cleanup and a documented ownership contract, and read for using declarations where the runtime supports them` `source=typescript:6.2` `exceptions=compelling-reason`

Rule of Zero applies: classes that manage no resources directly need no explicit lifecycle methods. Resource-owning classes implement explicit cleanup (close(), dispose(), or Symbol.dispose/Symbol.asyncDispose where supported) and document the ownership contract.

Use using declarations for Disposable resources where the runtime supports them (the RAII analogue).

## 6.3 Inheritance

### TS-042 · Inheritance

`origin=handbook` `classification=Required+Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=tsc:noImplicitOverride` `manual=Confirm tsc --noEmit ran clean; read inheritance for is-a relationships and for implementation inheritance used where composition would do` `source=typescript:6.3` `exceptions=team-lead,compelling-reason`

Required: Public inheritance shall model "is-a" relationships. Never redefine an inherited non-virtual method without override semantics — use the override keyword. Enforced by tsc(noImplicitOverride: true) [Required].

Recommended: Prefer composition over implementation inheritance (the C++ standard applies unchanged).

## 6.4 Encapsulation

### TS-043 · No multi-link traversal

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read for chains of method calls that traverse several objects in one statement` `source=typescript:6.4` `exceptions=team-lead`

Do not traverse multiple links in a single statement. Use named temporaries. `obj.getDepartment().getManager().getName()` is incorrect; name each intermediate: `const dept = obj.getDepartment(); const mgr = dept.getManager(); const name = mgr.getName();`.

## 7. Error Handling

## 7.1 Exceptions and Result Types

### TS-044 · Errors and result types

`origin=handbook` `classification=Required+Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read throw statements for Error subclasses rather than string or object literals; read hot paths and API boundaries for one error style per module` `source=typescript:7.1` `exceptions=team-lead,compelling-reason`

Required: Throw Error subclasses, never string or object literals. Define a small custom error hierarchy per package (class Sgf4FormatError extends Error).

Recommended: In hot paths and at API boundaries, a Result<T, E> discriminated union return (the analogue of the C++ outcome::result<T> rule) is preferred over throwing. One style per module — do not mix throwing and result-returning for the same failure modes.

```
type Result<T, E> = { ok: true; value: T } | { ok: false; error: E };
```

## 7.2 Assertions

### TS-045 · Assertions

`origin=handbook` `classification=Required+Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read assertion calls: they document invariants only, and input at trust boundaries is validated by explicit checks with typed errors` `source=typescript:7.2` `exceptions=team-lead,compelling-reason`

Recommended: Use assertions (invariant-style helpers, Node assert) liberally to document invariants and detect programming errors.

Required: Assertions document invariants only. Input validation at trust boundaries uses explicit checks with typed errors.

## 7.3 Exception Safety

### TS-046 · Exception safety

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read finally blocks and dispose methods for calls that could throw and escape; read fallible constructors for a factory returning Result<T, E>` `source=typescript:7.3` `exceptions=team-lead`

Cleanup paths (finally, dispose) must never throw unhandled exceptions. Catch and handle anything that could escape.

A failed constructor leaves no partially-usable object: prefer factory functions returning Result<T, E> over throwing constructors for fallible construction.

## 8. File and Module Layout

## 8.1 Files

### TS-047 · Files

`origin=handbook` `classification=Required+Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read the file for its one primary class or component; measure file and function lengths` `source=typescript:8.1` `exceptions=team-lead,compelling-reason`

Required: One primary class/component per file. Closely related helper types may be co-located.

Recommended: Files should not exceed roughly 400 lines; functions should fit within approximately 100 lines (the C++ §8.4 rule applies unchanged).

## 8.2 Import Order

### TS-048 · Import order and cycles

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=eslint:import/order` `manual=Confirm the eslint import/order check ran clean on the whole file; read for circular imports and for shared constants and types in a leaf module that imports nothing from the package` `source=typescript:8.2` `exceptions=team-lead`

Order imports as: (1) node/built-in modules, (2) third-party packages, (3) project-internal modules, (4) relative imports. Alphabetize within groups. Enforced by eslint(import/order) [Required].

No circular imports. Shared constants/types live in a leaf module that imports nothing from the package.

## 8.3 Exports

### TS-049 · Exports

`origin=handbook` `classification=Required+Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read package entry points for an explicit public surface and for export *, and read for default exports` `source=typescript:8.3` `exceptions=team-lead,compelling-reason`

Required: Package entry points (index.ts) define the public surface explicitly. Avoid export * except in deliberate barrel files.

Recommended: Use named exports over default exports (refactor-safe renaming, clearer imports).

## 8.4 Side Effects

### TS-050 · No side effects on import

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read module top level for network, filesystem or global-mutation calls outside constant initialization` `source=typescript:8.4` `exceptions=team-lead`

Importing a module shall not trigger observable side effects (network, filesystem, global mutation) other than constant initialization. Initialization happens in an explicit init()/main() called by the entry point.

## 9. Type Design

## 9.1 Interfaces vs Type Aliases

### TS-051 · Interfaces vs type aliases

`origin=handbook` `classification=Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read type declarations for the interface or type keyword the rule assigns to each kind` `source=typescript:9.1` `exceptions=compelling-reason`

Use interface for object shapes that may be extended; use type for unions, intersections, mapped types, and function types.

## 9.2 Narrowing

### TS-052 · Narrowing untrusted input

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Critical` `check=none` `manual=Read every network, filesystem and user input for a runtime schema validator with types flowing from it; search for casts of JSON.parse output` `source=typescript:9.2` `exceptions=team-lead`

Validate untrusted input (network, filesystem, user) with runtime schema validators (e.g. zod, valibot) and let types flow from the schema (z.infer). Never cast JSON.parse output directly.

## 9.3 Generics

### TS-053 · Generics

`origin=handbook` `classification=Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read generic parameters for meaningful names where a single letter is unclear and for constraints` `source=typescript:9.3` `exceptions=compelling-reason`

Name generic parameters meaningfully (TValue, TError) when a single letter is unclear. Constrain generics (<T extends Foo>) rather than accepting everything.

## 9.4 Utility Types

### TS-054 · Utility types

`origin=handbook` `classification=Recommended` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Read hand-rolled mapped types for a built-in utility type that covers them` `source=typescript:9.4` `exceptions=compelling-reason`

Prefer built-in utility types (Partial, Required, Pick, Omit, Record, Readonly) over hand-rolled mapped types.

## 10. Platform Abstraction

### TS-055 · Platform and environment abstraction

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Search for typeof window, process.env, Deno and Bun outside the platform and config modules; read the typed config module for validation and defaults` `source=typescript:10` `exceptions=team-lead`

Do not scatter environment checks (typeof window, process.env, Deno, Bun) through source files. Isolate platform and environment differences behind a single platform module, selected at build time or via dependency injection (the C++ §10 rule applies unchanged).

Environment variables are read exactly once, in a typed config module with validation and defaults — never ad hoc process.env.* throughout the code.

## 11. Testing

### TS-056 · Tests

`origin=handbook` `classification=Required+Recommended` `applies=TypeScript,JavaScript,tests` `severity=Warning` `check=none` `manual=Read the change for tests of new logic; read tests for seeded randomness, fake timers, no network, golden vectors for binary formats and behavior-statement names` `source=typescript:11` `exceptions=team-lead,compelling-reason`

Required: New logic ships with tests in the same change (vitest or jest, colocated *.test.ts or a tests/ tree matching source layout).

Recommended: Tests are deterministic: seeded RNGs, fake timers, no network. Binary-format code shall include hand-constructed golden vectors, not only round-trip self-consistency checks.

Recommended: Name tests as behavior statements (it("decodes a MIXED record via the split map")).

## 12. Tooling

## 12.1 prettier

### TS-057 · Format with prettier before commit

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=prettier:check` `manual=none` `source=typescript:12.1` `exceptions=team-lead`

The repository root contains .prettierrc encoding the formatting rules from section 3. All code shall be formatted before commit. Most editors can format on save. `prettier --write <file>` applies formatting; `prettier --check <file>` checks only.

## 12.2 eslint

### TS-058 · eslint on changed files

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=eslint:required` `manual=Confirm eslint ran on every changed file with Required rules clean on new and modified code; read Recommended warnings and judge whether addressing them is practical` `source=typescript:12.2` `exceptions=team-lead`

The repository root contains eslint.config.js (flat config) encoding the static analysis rules from sections 4 to 7, with @typescript-eslint type-checked rules enabled. Each rule is annotated [Required] or [Recommended]. Run `eslint <file>`. Required rules should pass clean on new and modified code. Recommended rules may produce warnings; address them where practical.

## 12.3 TypeScript compiler

### TS-059 · Type-check every build

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=tsc:noEmit` `manual=none` `source=typescript:12.3` `exceptions=team-lead`

Run `tsc --noEmit`. Type checking is part of every build. strict mode is non-negotiable.

## 12.4 Build Verification

### TS-060 · Build verification before commit

`origin=handbook` `classification=Required` `applies=TypeScript,JavaScript` `severity=Warning` `check=none` `manual=Confirm the recorded evidence for all four steps before the commit` `source=typescript:12.4` `exceptions=team-lead`

Before committing, always:

- Format with prettier
- Run eslint on changed files
- Run tsc --noEmit without errors
- Run tests

## 13. References

The page names these references; they carry no requirement.

- SuperGenius C++ Coding Standards, Revision 2.0 (this document's parent).
- Microsoft TypeScript Handbook.
- Google TypeScript Style Guide.
- typescript-eslint project. Recommended and stylistic rule sets.

## Source coverage

| Source section | Requirement lines | Rules |
| --- | --- | --- |
| 1 | none | TS-001, TS-002 |
| 1.1 | none | TS-003 |
| 2 | none | TS-004, TS-005, TS-006 |
| 2.1 | 1 required | TS-004 |
| 2.2 | 3 required, 2 recommended | TS-005, TS-006 |
| 3 | none | TS-007, TS-008, TS-009, TS-010, TS-011, TS-012, TS-013, TS-014, TS-015, TS-016, TS-017, TS-018 |
| 3.1 | 3 required | TS-007, TS-008, TS-009 |
| 3.2 | 3 required, 1 recommended | TS-010, TS-011, TS-012 |
| 3.3 | 1 recommended | TS-013 |
| 3.4 | 2 required | TS-014 |
| 3.5 | 2 required | TS-015, TS-016 |
| 3.6 | 2 required | TS-017 |
| 3.7 | 1 recommended | TS-018 |
| 4 | none | TS-019, TS-020, TS-021, TS-022, TS-023, TS-024 |
| 4.1 | none | TS-019 |
| 4.2 | 2 required | TS-020 |
| 4.3 | 1 required, 2 recommended | TS-021 |
| 4.4 | 1 required | TS-022 |
| 4.5 | 1 required | TS-023 |
| 4.6 | 1 required | TS-024 |
| 5 | none | TS-025, TS-026, TS-027, TS-028, TS-029, TS-030, TS-031, TS-032, TS-033, TS-034, TS-035, TS-036, TS-037, TS-038 |
| 5.1 | 2 required | TS-025, TS-026 |
| 5.2 | 2 required | TS-027 |
| 5.3 | 1 required, 1 recommended | TS-028 |
| 5.4 | 1 required | TS-029 |
| 5.5 | 1 required, 1 recommended | TS-030 |
| 5.6 | 1 required | TS-031 |
| 5.7 | 1 required, 1 recommended | TS-032 |
| 5.8 | 1 required, 2 recommended | TS-033 |
| 5.9 | 2 required, 1 recommended | TS-034 |
| 5.10 | 1 recommended | TS-035 |
| 5.11 | 1 required | TS-036 |
| 5.12 | 1 required | TS-037 |
| 5.13 | 1 required | TS-038 |
| 6 | none | TS-039, TS-040, TS-041, TS-042, TS-043 |
| 6.1 | 4 required, 1 recommended | TS-039, TS-040 |
| 6.2 | 2 recommended | TS-041 |
| 6.3 | 1 required, 1 recommended | TS-042 |
| 6.4 | 1 required | TS-043 |
| 7 | none | TS-044, TS-045, TS-046 |
| 7.1 | 1 required, 1 recommended | TS-044 |
| 7.2 | 1 required, 1 recommended | TS-045 |
| 7.3 | 2 required | TS-046 |
| 8 | none | TS-047, TS-048, TS-049, TS-050 |
| 8.1 | 1 required, 1 recommended | TS-047 |
| 8.2 | 2 required | TS-048 |
| 8.3 | 1 required, 1 recommended | TS-049 |
| 8.4 | 1 required | TS-050 |
| 9 | none | TS-051, TS-052, TS-053, TS-054 |
| 9.1 | 1 recommended | TS-051 |
| 9.2 | 1 required | TS-052 |
| 9.3 | 1 recommended | TS-053 |
| 9.4 | 1 recommended | TS-054 |
| 10 | 2 required | TS-055 |
| 11 | 1 required, 2 recommended | TS-056 |
| 12 | none | TS-057, TS-058, TS-059, TS-060 |
| 12.1 | none | TS-057 |
| 12.2 | none | TS-058 |
| 12.3 | none | TS-059 |
| 12.4 | none | TS-060 |
| 13 | none | no requirement |
