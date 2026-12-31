# C++ Coding Standards

This document is part of the GeniusDevAgent standards package; `coding-standards.md` is the entry point. It restates the SuperGenius C++ Coding Standards, Revision 2.0 (June 2026), as rules with IDs. The source page is published at https://docs.gnus.ai/technical-information/software-engineering-handbook/c%2B%2B-coding-standards/ and is adapted from the Corelinux Consortium C++ Coding Standards (2000), modernized for C++17. Revision 2.0 supersedes Revision 1.0 (June 2000, last revised March 2020). Where this document and the page differ, the page governs.

The page classifies every rule one of two ways. **Required** is mandatory: deviations must be approved by the team lead, and its clang-tidy check should pass clean. **Recommended** should be followed unless there is a compelling reason to deviate; its clang-tidy check may produce warnings. A rule marked Required+Recommended carries sentences of both kinds, and its text says which sentence is which. Where the page states a sentence without a label in mandatory words such as shall, require or always, the rule that carries it is Required by the package's reading of that wording.

## 1. Scope

### CPP-001 · Scope and classification

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Confirm each finding cites a rule of this standard and names the classification it is filed under` `source=cpp:1` `exceptions=team-lead`

This document defines the coding standards for the SuperGenius C++ codebase, and every rule in it is classified as either Required or Recommended. Required is mandatory: deviations must be approved by the team lead, and the clang-tidy check should pass clean. Recommended should be followed unless there is a compelling reason to deviate; the clang-tidy check may produce warnings. The automated enforcement configuration lives in `.clang-tidy` and `.clang-format` at the repository root; section 12 (Tooling) gives usage.

### CPP-002 · General principles

`origin=handbook` `classification=Recommended` `applies=C++` `severity=Warning` `check=none` `manual=Read the change for clarity, simplicity, explicitness, consistency and scope when weighing a finding or a design choice` `source=cpp:1.1` `exceptions=compelling-reason`

The page states these principles without a label, so this rule is Recommended. The primary goal is maintainability. The other considerations, in priority order, are correctness, readability, consistency, clarity, portability, simplicity, and finally efficiency. When in doubt, strive for clarity first, then efficiency. Think of the reader. Keep it simple. Break down complexity. Be explicit: avoid implicit or obscure language features. Be consistent. Minimize scope, both logical and visual.

## 2. Comments

### CPP-003 · File headers

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read the top of every changed source and header file for a Doxygen-compatible comment` `source=cpp:2.1` `exceptions=team-lead`

Every source and header file shall have a top-of-file comment. Use Doxygen-compatible format.

```cpp
/**
 * @file MyClass.hpp
 * @brief Brief description of the file's purpose.
 * @author Jane Smith
 */
```

### CPP-004 · Function and interface comments

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read the header for a comment above every public function and interface, sized to the function` `source=cpp:2.2` `exceptions=team-lead`

All public functions and interfaces shall have header comments in the `.hpp` file. The comment size should match the function's size and complexity.

```cpp
/**
 * @brief Attaches a rendering window to the context.
 * @param rendWin  The window to attach.
 * @return false on failure.
 */
virtual bool AttachRenderWindow(IRenderWindow *rendWin) = 0;
```

### CPP-005 · Inline comments

`origin=handbook` `classification=Required+Recommended` `applies=C++` `severity=Warning` `check=none` `manual=Read the comments in the changed code for their form, placement and indentation` `source=cpp:2.3` `exceptions=team-lead,compelling-reason`

Required: Use C++ single-line comments (`//`) for inline comments. Trailing comments at a closing brace are indented one level from the brace. Block comments are at the same indentation level as the code they describe.

Recommended: Prefer block comments (on their own line) over trailing comments. Use trailing comments only for special annotations.

## 3. Code layout

### CPP-006 · Allman braces and do/while placement

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=clang-format:BreakBeforeBraces` `manual=Confirm the check ran clean on the whole file` `source=cpp:3.1` `exceptions=team-lead`

Use Allman / Ullman brace style. Braces are always on their own line, at the same indentation level as the statement that precedes them. The code within braces is indented one level. Put the `while` in a `do/while` statement on the same line as the closing brace.

```cpp
void DoSomething()
{
    if ( x != y )
    {
        y = x;
    }
    else
    {
        // ...
    }
}

do
{
    ++x;
} while ( x < y );
```

Enforced by clang-format(BreakBeforeBraces: Allman).

### CPP-007 · Braces on every control statement

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=clang-tidy:readability-braces-around-statements` `manual=Confirm the check ran clean on the whole file` `source=cpp:3.1` `exceptions=team-lead`

Always use braces on `if`, `for`, `while`, and `do/while` statements, even when the body is a single statement.

```cpp
// Correct
if ( condition )
{
    DoWork();
}

// Incorrect
if ( condition )
    DoWork();
```

Enforced by clang-tidy(readability-braces-around-statements) [Required].

### CPP-008 · Indentation and spacing

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=clang-format:IndentWidth` `manual=Confirm the check ran clean on the whole file` `source=cpp:3.2` `exceptions=team-lead`

Indentation is 4 spaces. Do not use tabs. Balance spacing inside parentheses: space after `(` and before `)` when arguments are present; no spaces in empty argument lists. Do not space between a function name and the opening parenthesis. Do not use spaces between a dereference operator and its operand. Balance spacing on either side of binary operators. Do not space before separators (semicolon, comma) but do space after them.

```cpp
void DoFunction();                  // no args — no spaces
void DoFunction( ObjectRef aRef );  // args — spaces inside parens
DoFunction( arg );   // correct
DoFunction ( arg );  // incorrect
val = *pFoo;   // correct
val = * pFoo;  // incorrect
```

Enforced by clang-format(IndentWidth: 4, UseTab: Never), clang-format(SpacesInParentheses: true, SpaceBeforeParens: ControlStatements) and clang-format(PointerAlignment: Left).

### CPP-009 · Column limit

`origin=handbook` `classification=Recommended` `applies=C++` `severity=Warning` `check=clang-format:ColumnLimit` `manual=Confirm the check ran clean on the whole file` `source=cpp:3.3` `exceptions=compelling-reason`

Recommended: Lines should not exceed 120 columns. Enforced by clang-format(ColumnLimit: 120). The original 2000 standard specified 78 columns; this was revised to 120 for modern displays and C++17 code density.

### CPP-010 · Line wrapping

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=clang-format:BreakBeforeBinaryOperators` `manual=Confirm the check ran clean on the whole file` `source=cpp:3.4` `exceptions=team-lead`

When wrapping a line, indent the continuation past the current indent column. Wrap conditional expressions after the logical operators. Wrap long function signatures after a parameter comma, with indentation.

```cpp
if ( theNameOfTheGame == aGameName &&
     theTimeBeingPlayed > aLimit )
{
    // ...
}

void ClassMethod::SetValues( ObjectCref a1, ObjectCref a2, StringCref aName,
                             IntCref aValue )
{
    // ...
}
```

Enforced by clang-format(BreakBeforeBinaryOperators: None) and clang-format(BinPackParameters: false).

### CPP-011 · Declarations and statements

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read each declaration and statement in the changed code for a line of its own` `source=cpp:3.5` `exceptions=team-lead`

Start each declaration on a new line. Put one statement per line (except for trivial in-line accessors in headers).

### CPP-012 · Switch statement layout and default case

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=clang-format:IndentCaseLabels` `manual=Confirm the check ran clean on the whole file; read every switch for a default case` `source=cpp:3.6` `exceptions=team-lead`

All `switch` statements shall have a `default` case. Indent `case` labels one level from the `switch`. Indent the case body one level from the `case`. The `break` is at the same indentation as the body.

```cpp
switch ( variable )
{
    case 1:
        DoSomething();
        break;
    case 2:
        DoOther();
        break;
    default:
        break;
}
```

Enforced by clang-format(IndentCaseLabels: true).

### CPP-013 · Access modifiers

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=clang-format:AccessModifierOffset` `manual=Confirm the check ran clean on the whole file; read each class for the access-control order` `source=cpp:3.7` `exceptions=team-lead`

`public`, `protected`, and `private` appear flush with the `class` keyword (no additional indentation). Access controls appear in this order: `public`, `protected`, `private` (methods), then `protected`, `private` (data members). Empty access-control sections may be omitted.

Enforced by clang-format(AccessModifierOffset: 0).

### CPP-014 · Namespaces

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=clang-format:NamespaceIndentation` `manual=Confirm the check ran clean on the whole file` `source=cpp:3.8` `exceptions=team-lead`

Namespace bodies are indented one level. Use nested namespace syntax (C++17).

```cpp
namespace sgns::storage
{
    // indented one level
}
```

Enforced by clang-format(NamespaceIndentation: All, CompactNamespaces: false).

### CPP-015 · Blank lines around block comments

`origin=handbook` `classification=Recommended` `applies=C++` `severity=Warning` `check=clang-format:MaxEmptyLinesToKeep` `manual=Confirm the check ran clean on the whole file` `source=cpp:3.9` `exceptions=compelling-reason`

Recommended: Use blank lines before and after block comments to visually separate code chunks. Enforced by clang-format(MaxEmptyLinesToKeep: 1).

## 4. Naming conventions

### CPP-016 · Naming summary table

`origin=handbook` `classification=Required+Recommended` `applies=C++` `severity=Warning` `check=clang-tidy:readability-identifier-naming` `manual=Confirm the check ran clean on the whole file` `source=cpp:4.1` `exceptions=team-lead,compelling-reason`

New code shall follow this table. The Enforced column is the page's own classification of each row.

| Entity | Case | Prefix | Example | Enforced |
| --- | --- | --- | --- | --- |
| Classes | PascalCase | — | ProcessingNode | Required |
| Structs | PascalCase | — | CrdtOptions | Required |
| Enums | PascalCase | — | DatabaseError | Required |
| Enum constants | UPPER_CASE | — | NOT_FOUND | Recommended |
| Functions (free) | PascalCase | — | CreateLogger | Recommended |
| Methods (member) | PascalCase | — | GetValue() | Recommended |
| Variables (local) | camelCase | — | localVar | Recommended |
| Parameters | camelCase | — | nodeId | Recommended |
| Member variables | camelCase | m_ | m_nodeId | Recommended |
| Compile-time constants | PascalCase | k | kMaxRetryCount | Recommended |
| Global constants | PascalCase | k | kDefaultPort | Recommended |

Enforced by clang-tidy(readability-identifier-naming) [Recommended]. Naming is classified as Recommended because the codebase is transitioning: some files still use trailing-underscore members (`node_id_`) or camelCase free functions (`createLogger`). Sections 4.2 to 4.7 state each row in full.

### CPP-017 · Type names

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=clang-tidy:readability-identifier-naming` `manual=Confirm the check ran clean on the whole file` `source=cpp:4.2` `exceptions=team-lead`

Required: Types start with an uppercase letter and use PascalCase (also known as UpperCamelCase). These are the classes, structs and enums that the summary table in section 4.1 marks Required.

```cpp
class TokenAmount { };
struct CrdtOptions { };
enum class DatabaseError : uint8_t { };
```

The summary table names clang-tidy(readability-identifier-naming) [Recommended] as its enforcement; the check's own tag is Recommended while this rule is Required.

### CPP-018 · Variable and parameter names

`origin=handbook` `classification=Recommended` `applies=C++` `severity=Warning` `check=clang-tidy:readability-identifier-naming` `manual=Confirm the check ran clean on the whole file; read the names for Hungarian notation and type prefixes` `source=cpp:4.3` `exceptions=compelling-reason`

Recommended: Local variables and parameters use camelCase (lowerCamelCase): first word lowercase, subsequent words capitalized. Do not use Hungarian notation or type prefixes (`a`, `p`, `l`, etc.).

```cpp
int itemCount = 0;
void Process( const std::string &nodeId );
```

### CPP-019 · Member variable names

`origin=handbook` `classification=Recommended` `applies=C++` `severity=Warning` `check=clang-tidy:readability-identifier-naming` `manual=Confirm the check ran clean on the whole file; read structs used as data carriers for an m_ prefix on public members` `source=cpp:4.4` `exceptions=compelling-reason`

Recommended: Non-public member variables use `m_` prefix followed by camelCase. Do not use `m_` prefix for public members of simple structs used as data carriers.

```cpp
class ProcessingNode
{
private:
    std::string m_nodeId;
    std::chrono::seconds m_ttl;
};

struct Point
{
    double x;
    double y;
};
```

### CPP-020 · Compile-time constants and magic numbers

`origin=handbook` `classification=Required+Recommended` `applies=C++` `severity=Warning` `check=clang-tidy:cppcoreguidelines-avoid-magic-numbers` `manual=Confirm the check ran clean on the whole file; read constant declarations for the k prefix and for #define or UPPER_CASE` `source=cpp:4.5` `exceptions=team-lead,compelling-reason`

Recommended: Compile-time constants use `k` prefix followed by PascalCase.

```cpp
constexpr int kMaxRetryCount = 3;
inline constexpr size_t kPublicKeySize = 32;
static constexpr uint64_t kDefaultPort = 3000;
```

Required: the magic-number check clang-tidy(cppcoreguidelines-avoid-magic-numbers) [Required], with `0`, `1`, `-1`, and `2` allowed in trivial contexts. The same paragraph of the page states, without a label of its own, two prohibitions that stand with that Required check: do not use `#define` for value constants; do not use UPPER_CASE for constants. Section 5.16 (CPP-039) states the `#define` prohibition as Required.

### CPP-021 · Function and method names

`origin=handbook` `classification=Required+Recommended` `applies=C++` `severity=Warning` `check=clang-tidy:readability-identifier-naming` `manual=Confirm the check ran clean on the whole file; read every accessor, mutator and factory name for its Get, Is, Has, Set, Create or Destroy prefix` `source=cpp:4.6` `exceptions=team-lead,compelling-reason`

Recommended: Functions and methods use PascalCase with a verb-noun pattern. Boolean accessor methods start with `Is` or `Has` and return `bool`.

Required: Accessor methods (returning a value) start with `Get` and should be `const`. Mutator methods (setting a value) start with `Set` and do not return values. Factory creation functions start with `Create`. Factory destruction functions start with `Destroy`.

```cpp
void SetName( const std::string &name );
bool IsEmpty() const;
int GetCount() const;
std::shared_ptr<Thread> CreateThread();
void DestroyThread( std::shared_ptr<Thread> t );
```

### CPP-022 · Spelling and clarity

`origin=handbook` `classification=Required+Recommended` `applies=C++` `severity=Warning` `check=none` `manual=Read every new identifier for spelling, abbreviation and uniqueness within its function` `source=cpp:4.7` `exceptions=team-lead,compelling-reason`

Required: Use correct English spelling. Avoid abbreviations except for well-known domain terms. Make all identifiers unique within a function.

Recommended: Make names clearly unique within their scope. Avoid similar-sounding names.

## 5. Language usage

### CPP-023 · C++17 only

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read the changed code for C++20 or later features` `source=cpp:5.1` `exceptions=team-lead`

Code targets C++17. Do not use C++20 (or later) features.

### CPP-024 · Initialize every variable

`origin=handbook` `classification=Required` `applies=C++` `severity=Critical` `check=clang-tidy:cppcoreguidelines-init-variables` `manual=Confirm the check ran clean on the whole file` `source=cpp:5.2` `exceptions=team-lead`

All variables must be initialized at the point of declaration. If the value is not yet known, initialize pointers to `nullptr` and arithmetic types to `0`.

```cpp
int count = 0;
std::string name;
Logger logger = nullptr;
```

Enforced by clang-tidy(cppcoreguidelines-init-variables) [Required].

### CPP-025 · Constructor initializer lists

`origin=handbook` `classification=Required+Recommended` `applies=C++` `severity=Warning` `check=clang-tidy:cppcoreguidelines-prefer-member-initializer` `manual=Confirm the check ran clean on the whole file; read each initializer list for declaration order` `source=cpp:5.2` `exceptions=team-lead,compelling-reason`

Required: List members in a constructor initialization list in the order they are declared in the class header. Enforced by clang-format(BreakConstructorInitializers: BeforeComma, ConstructorInitializerIndentWidth: 4).

Recommended: Prefer member initializer lists over assignment in the constructor body. Enforced by clang-tidy(cppcoreguidelines-prefer-member-initializer) [Recommended].

```cpp
// Preferred
MyClass::MyClass( int value, const std::string &name )
    : m_value( value )
    , m_name( name )
{ }

// Acceptable but not preferred
MyClass::MyClass( int value, const std::string &name )
{
    m_value = value;
    m_name = name;
}
```

### CPP-026 · nullptr

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=clang-tidy:modernize-use-nullptr` `manual=Confirm the check ran clean on the whole file` `source=cpp:5.3` `exceptions=team-lead`

Use `nullptr`, never `NULL`, `0`, or `NULLPTR` for null pointers. Enforced by clang-tidy(modernize-use-nullptr) [Required].

### CPP-027 · Explicit casts

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=clang-tidy:google-readability-casting` `manual=Confirm the check ran clean on the whole file; read narrowing conversions for an explicit cast` `source=cpp:5.4` `exceptions=team-lead`

Use explicit C++-style casts. Never rely on implicit compiler conversions for pointer or arithmetic narrowing.

```cpp
auto value = static_cast<uint32_t>( rawValue );
auto ptr = dynamic_cast<Derived *>( basePtr );
```

Enforced by clang-tidy(google-readability-casting) [Required].

### CPP-028 · const correctness

`origin=handbook` `classification=Required+Recommended` `applies=C++` `severity=Warning` `check=clang-tidy:readability-make-member-function-const` `manual=Confirm the check ran clean on the whole file; read signatures, parameters and return types for const` `source=cpp:5.5` `exceptions=team-lead,compelling-reason`

Required: Use `const` on every function, parameter, return value, and variable that will not be modified. Pass non-modifiable objects by `const` reference, not by value. Never return handles (references, pointers, iterators) to private object internals from `const` member functions. If a handle must be returned, make it `const`.

```cpp
void Process( const Transaction &txn );
```

Recommended: All accessor (getter) member functions should be `const`. Enforced by clang-tidy(readability-make-member-function-const) [Recommended].

### CPP-029 · noexcept

`origin=handbook` `classification=Recommended` `applies=C++` `severity=Warning` `check=clang-tidy:modernize-use-noexcept` `manual=Confirm the check ran clean on the whole file` `source=cpp:5.6` `exceptions=compelling-reason`

Recommended: Declare functions `noexcept` if they are guaranteed not to throw. This is especially important for move constructors, move assignment, destructors, and simple accessors. Enforced by clang-tidy(modernize-use-noexcept) [Recommended].

```cpp
uint64_t Value() const noexcept;
~MyClass() = default;  // destructors are implicitly noexcept
```

The project uses `outcome::result<T>` for error propagation rather than exceptions in hot paths. Functions using `outcome::result` should still be declared `noexcept` when they don't throw.

### CPP-030 · auto

`origin=handbook` `classification=Recommended` `applies=C++` `severity=Warning` `check=none` `manual=Read each auto declaration for whether the type is obvious from the initializer` `source=cpp:5.7` `exceptions=compelling-reason`

Recommended: Prefer `auto` for variable declarations where the type is obvious from the initializer. Avoid `auto` where the type is not immediately clear to the reader.

```cpp
auto logger = base::createLogger( "Tag" );          // clear
auto it = map.find( key );                           // clear
uint64_t count = GetCount();                         // better than auto when type matters
```

### CPP-031 · Range-based for and standard algorithms

`origin=handbook` `classification=Recommended` `applies=C++` `severity=Warning` `check=none` `manual=Read loops for a range-based for or a standard algorithm in place of an iterator or hand-written loop` `source=cpp:5.8` `exceptions=compelling-reason`

Recommended: Prefer range-based `for` loops over iterator-based loops where possible. Prefer standard algorithms over hand-written loops.

### CPP-032 · Enumerations

`origin=handbook` `classification=Required+Recommended` `applies=C++` `severity=Warning` `check=clang-tidy:readability-identifier-naming.EnumConstantCase` `manual=Confirm the check ran clean on the whole file; read each enum for the class keyword` `source=cpp:5.9` `exceptions=team-lead,compelling-reason`

Required: Prefer `enum class` (scoped enumerations) over unscoped `enum`.

Recommended: Specify the underlying type for `enum class` when size matters. Enum constant names use UPPER_CASE. Enforced by clang-tidy(readability-identifier-naming.EnumConstantCase) [Recommended].

```cpp
enum class DatabaseError : uint8_t
{
    OK,
    NOT_FOUND,
    CORRUPTION
};
```

Some code uses PascalCase for scoped enum constants (for example `ParseMode::Strict`). This produces warnings under the current tooling; new code should use UPPER_CASE.

### CPP-033 · goto

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=clang-tidy:cppcoreguidelines-avoid-goto` `manual=Confirm the check ran clean on the whole file` `source=cpp:5.10` `exceptions=team-lead`

`goto` is never permitted. Enforced by clang-tidy(cppcoreguidelines-avoid-goto) [Required].

### CPP-034 · Switch statement cases

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read every non-empty case for its break, return or fall-through comment, and every switch for a default case` `source=cpp:5.11` `exceptions=team-lead`

All `switch` statements shall have a `default` case (the same requirement as section 3.6, CPP-012). Each non-empty `case` shall end with a `break`, `return`, or explicit comment documenting intentional fall-through.

### CPP-035 · Conditional expressions

`origin=handbook` `classification=Required+Recommended` `applies=C++` `severity=Warning` `check=clang-tidy:readability-implicit-bool-conversion` `manual=Confirm the check ran clean on the whole file; read conditions and ternaries for positive logic and for side effects` `source=cpp:5.12` `exceptions=team-lead,compelling-reason`

Required: All non-boolean comparison expressions shall use an explicit comparison operator. Do not rely on implicit conversion to `bool`. Enforced by clang-tidy(readability-implicit-bool-conversion) [Required].

```cpp
if ( ptr != nullptr )  // correct
if ( ptr )             // incorrect
```

Recommended: Minimize negative comparisons; prefer positive logic. Use `if/else` blocks rather than the ternary operator (`?:`) when the intent is to execute code for side effects, not just to select a value.

### CPP-036 · Loops

`origin=handbook` `classification=Recommended` `applies=C++` `severity=Warning` `check=none` `manual=Read each loop for its kind, its direction, and its break and continue statements` `source=cpp:5.13` `exceptions=compelling-reason`

Recommended: Use `for` loops when the loop control needs initialization or recalculation; otherwise use `while`. Count `for` loops in ascending order. Minimize use of `break` in loops; use it only for abnormal early exit. Use `continue` sparingly, with a comment explaining why.

### CPP-037 · Pre-increment and pre-decrement

`origin=handbook` `classification=Recommended` `applies=C++` `severity=Warning` `check=none` `manual=Read each increment and decrement for whether post semantics are logically required` `source=cpp:5.14` `exceptions=compelling-reason`

Recommended: Default to pre-increment (`++i`) and pre-decrement (`--i`) unless post-increment/decrement semantics are logically required.

### CPP-038 · Floating-point

`origin=handbook` `classification=Required+Recommended` `applies=C++` `severity=Warning` `check=none` `manual=Read every floating-point comparison for equality and every floating-point type for necessity` `source=cpp:5.15` `exceptions=team-lead,compelling-reason`

Required: Do not compare floating-point numbers for equality.

Recommended: Use floating-point numbers only where necessary (graphics, physics).

### CPP-039 · Macros

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read every macro definition for its purpose and layout` `source=cpp:5.16` `exceptions=team-lead`

Replace `#define` value constants with `constexpr` or `inline constexpr`. Use macros only for include guards and unavoidable platform/compiler integration. Multi-statement macros shall have one statement per line, properly backslash-continued.

### CPP-040 · Stack versus heap and smart pointers

`origin=handbook` `classification=Required` `applies=C++` `severity=Critical` `check=none` `manual=Read every allocation and delete for a matching pair and a smart pointer at the point of allocation` `source=cpp:5.17` `exceptions=team-lead`

Match `new` with `delete` and `new[]` with `delete[]`. Prefer stack allocation. When heap allocation is needed, use `std::unique_ptr` (or `std::shared_ptr` when shared ownership is required). Never use raw `new`/`delete` in application code: wrap in smart pointers at the point of allocation.

## 6. Class design

### CPP-041 · Interfaces

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=clang-tidy:misc-non-private-member-variables-in-classes` `manual=Confirm the check ran clean on the whole file; read the class for an abstract interface, a minimal complete header, and member functions that need private data` `source=cpp:6.1` `exceptions=team-lead`

Program to an interface, not an implementation. Define abstract interfaces (pure virtual classes) and depend on them. Keep class interfaces minimal and complete: a developer should only need the `.hpp` file to use the class. Data members shall never be `public`. Prefer non-member, non-friend free functions over member functions to increase encapsulation; member functions should only be used when they need access to private data.

Enforced in part by clang-tidy(misc-non-private-member-variables-in-classes) [Required], which covers the public data member statement.

### CPP-042 · Rule of Zero and Rule of Five

`origin=handbook` `classification=Recommended` `applies=C++` `severity=Warning` `check=clang-tidy:cppcoreguidelines-special-member-functions` `manual=Confirm the check ran clean on the whole file` `source=cpp:6.2` `exceptions=compelling-reason`

Recommended: Follow the Rule of Zero/Five.

- Rule of Zero: if a class does not manage resources directly, do not declare any of the special member functions (destructor, copy/move constructors, copy/move assignment). Let the compiler generate them.
- Rule of Five: if a class manages resources directly, declare all five: destructor, copy constructor, copy assignment, move constructor, and move assignment.

Enforced by clang-tidy(cppcoreguidelines-special-member-functions) [Recommended].

### CPP-043 · Virtual destructors

`origin=handbook` `classification=Required` `applies=C++` `severity=Critical` `check=clang-tidy:bugprone-virtual-destructor` `manual=Confirm the check ran clean on the whole file; read every polymorphic base class for a virtual destructor` `source=cpp:6.2` `exceptions=team-lead`

Declare destructors `virtual` in all polymorphic base classes. Enforced by the clang-tidy(bugprone-*virtual-destructor checks) [Required].

### CPP-044 · Inheritance

`origin=handbook` `classification=Required+Recommended` `applies=C++` `severity=Warning` `check=clang-tidy:modernize-use-override` `manual=Confirm the check ran clean on the whole file; read each inheritance for an is-a relationship and for redefined non-virtual functions and default arguments` `source=cpp:6.3` `exceptions=team-lead,compelling-reason`

Required: Public inheritance shall model "is-a" relationships. Never redefine an inherited non-virtual function. Never redefine an inherited default parameter value. Enforced by clang-tidy(modernize-use-override) [Required].

Recommended: Differentiate between inheritance of interface and inheritance of implementation. Prefer composition over implementation inheritance.

### CPP-045 · Composition over inheritance

`origin=handbook` `classification=Recommended` `applies=C++` `severity=Warning` `check=none` `manual=Read each new class hierarchy for whether composition would serve` `source=cpp:6.4` `exceptions=compelling-reason`

Recommended: Favor object composition over class inheritance. Composition allows behavior to be combined at runtime and reduces rigid dependencies.

### CPP-046 · Encapsulation

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read each public interface for exposed implementation details and each statement for chained member calls` `source=cpp:6.5` `exceptions=team-lead`

Keep internal class structure hidden. Do not expose implementation details in the public interface. Do not traverse multiple links or member functions in a single statement. Use named temporaries.

```cpp
// Incorrect — hard to read and debug
auto name = obj->GetDepartment()->GetManager()->GetName();

// Correct
auto *dept = obj->GetDepartment();
auto *mgr = dept->GetManager();
auto name = mgr->GetName();
```

## 7. Error handling

### CPP-047 · outcome::result for fallible operations

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read each fallible operation for an outcome::result return, and each function that returns one for noexcept` `source=cpp:7.1` `exceptions=team-lead`

The project uses `outcome::result<T>` for fallible operations rather than C++ exceptions in hot paths. All functions returning `outcome::result<T>` shall be declared `noexcept` unless they have a specific reason to throw.

```cpp
outcome::result<Blob<32>> Blob::fromHex( std::string_view hex );
```

### CPP-048 · Assertions

`origin=handbook` `classification=Recommended` `applies=C++` `severity=Warning` `check=none` `manual=Read for assertions that document invariants` `source=cpp:7.2` `exceptions=compelling-reason`

Recommended: Use assertions liberally to document invariants and detect programming errors.

### CPP-049 · Exception safety

`origin=handbook` `classification=Required` `applies=C++` `severity=Critical` `check=none` `manual=Read every destructor for exceptions that could escape and every constructor that can fail` `source=cpp:7.3` `exceptions=team-lead`

Destructors must never throw exceptions. Catch and handle any exceptions that could escape a destructor. If a constructor fails, it shall leave the object in a well-defined state. In `outcome::result`-based code, use factory functions that return `outcome::result<T>` rather than throwing from constructors.

## 8. File layout

### CPP-050 · File extensions

`origin=handbook` `classification=Required+Recommended` `applies=C++` `severity=Warning` `check=none` `manual=Read the file names in the change` `source=cpp:8.1` `exceptions=team-lead,compelling-reason`

Required: Use `.hpp` for C++ header files and `.cpp` for C++ source files.

Recommended: Use `.h` and `.c` for C-style files only (discouraged).

### CPP-051 · One class per header

`origin=handbook` `classification=Required+Recommended` `applies=C++` `severity=Warning` `check=none` `manual=Read the headers for one class each and the source files for their functional area` `source=cpp:8.2` `exceptions=team-lead,compelling-reason`

Required: A class shall have a single header file. Closely related helper types may be co-located.

Recommended: Classes with a large number of member functions may split their implementation across multiple `.cpp` files organized by functional area.

### CPP-052 · Include order and header interdependence

`origin=handbook` `classification=Required+Recommended` `applies=C++` `severity=Warning` `check=clang-format:SortIncludes` `manual=Confirm the check ran clean on the whole file; read each header for includes it does not directly need` `source=cpp:8.3` `exceptions=team-lead,compelling-reason`

Recommended: Order includes as: (1) own header, (2) project headers, (3) third-party headers, (4) standard library headers. Enforced by clang-format(SortIncludes: true, IncludeBlocks: Preserve).

Required: Minimize header file interdependence. Use forward declarations where possible instead of `#include`.

### CPP-053 · Function and module file length

`origin=handbook` `classification=Recommended` `applies=C++` `severity=Warning` `check=none` `manual=Measure each new or modified function and module file` `source=cpp:8.4` `exceptions=compelling-reason`

Recommended: Functions should fit within approximately 100 lines. Module files should not exceed 10–15 pages.

## 9. Header file layout

### CPP-054 · Include guards

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read the top and bottom of every new header` `source=cpp:9.1` `exceptions=team-lead`

All headers must be guarded against multiple inclusion.

```cpp
#ifndef SUPERGENIUS_MYCLASS_HPP
#define SUPERGENIUS_MYCLASS_HPP
// ...
#endif // SUPERGENIUS_MYCLASS_HPP
```

`#pragma once` is an acceptable alternative for headers that are not part of the public API, but traditional guards are preferred for portability.

### CPP-055 · Header content

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read each header for static storage and for includes that a forward declaration would replace` `source=cpp:9.2` `exceptions=team-lead`

Do not allocate memory (define static storage) in header files. Include only what the header directly needs. Forward-declare types that are used only by reference or pointer.

### CPP-056 · Member order within a class

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read each class definition for the order of its members` `source=cpp:9.3` `exceptions=team-lead`

Within a class definition, members appear in this order:

1. `public:` constructors, destructor, operator overloads, accessors, mutators
2. `protected:` protected methods
3. `private:` private methods
4. `protected:` protected data members
5. `private:` private data members

## 10. Platform abstraction

### CPP-057 · Platform selection through the build target, not preprocessor branches

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read shared source for #ifdef or #elif platform trees and for the one platform header it includes` `source=cpp:10` `exceptions=team-lead`

Select the platform implementation through the build target, not `#ifdef` or `#elif` trees spread through common source files. Shared source code names one interface, and the build supplies exactly one platform implementation. This is compile-time dependency injection and follows the Dependency Inversion Principle. Platform-specific `#ifdef` use may remain inside the platform-specific implementation when required by vendor APIs, but do not scatter it through shared code.

For new C++ modules, use one logical header name with parallel platform trees:

```
include/
  ios/platform.h
  osx/platform.h
  linux/platform.h
  windows/platform.h
  android/platform.h
src/
  shared/app.cpp
  ios/platform.cpp
  osx/platform.cpp
  linux/platform.cpp
  windows/platform.cpp
  android/platform.cpp
```

Common code includes the same file on every OS: `#include <platform.h>`. Every platform-specific `platform.h` must honor the same public declarations. Place the implementations under `src/<platform>/`. Prefer a shared platform-neutral interface when the implementation would otherwise expose OS-specific types. If an existing project uses `#include "platform/Platform.hpp"`, retain that stable spelling and apply this same include-path selection rule.

### CPP-058 · One platform include directory and source set per CMake target

`origin=handbook` `classification=Required` `applies=build` `severity=Warning` `check=none` `manual=Read each CMake target for its one platform include directory and matching sources, and the project CMake for the unsupported-target check` `source=cpp:10` `exceptions=team-lead`

Select exactly one platform-specific include directory and the matching source files for each CMake target. Place these decisions in project-owned CMake files and use `target_include_directories()`/`target_sources()` rather than global `include_directories()` or a shared `-D` macro controlling code branches. For example, after a project-specific CMake file has chosen `_gnus_platform` from its target/toolchain:

```cmake
# Example target: gnus_core; set _gnus_platform to ios, osx, linux, etc.
target_include_directories(gnus_core BEFORE PRIVATE
    "${PROJECT_ROOT}/include/${_gnus_platform}")
target_sources(gnus_core PRIVATE
    "${PROJECT_ROOT}/src/${_gnus_platform}/platform.cpp")
```

The project's CMake code must reject an unsupported target instead of falling back to an arbitrary platform. Do not add several directories containing `platform.h` to the same target's search path.

### CPP-059 · Shared cmaketemplate with project-owned CMake

`origin=handbook` `classification=Required` `applies=build` `severity=Warning` `check=none` `manual=Read the project's CMake entry points for the cmaketemplate layout and the caller-relative include path` `source=cpp:10.1` `exceptions=team-lead`

GeniusVentures/cmaketemplate is the reusable build framework. Projects such as Genius AI Boss mount it as a Git submodule under `build/`:

```
project/
  build/                                # GeniusVentures/cmaketemplate submodule
    OSX/CMakeLists.txt
    iOS/CMakeLists.txt
    Linux/CMakeLists.txt
    Android/CMakeLists.txt
    Windows/CMakeLists.txt
    CommonBuildParameters.cmake        # forwards into project/cmake from platform entry point
  cmake/
    CommonBuildParameters.cmake        # project-specific dependency/target rules
  include/
    osx/platform.h
    ios/platform.h
  src/
    osx/platform.cpp
    ios/platform.cpp
    CMakeLists.txt
```

`build/<Platform>/CMakeLists.txt` handles the platform toolchain and shared compiler options, then includes `../CommonBuildParameters.cmake`. That helper calls `include(../../cmake/CommonBuildParameters.cmake)`; CMake resolves this relative path from the calling `build/<Platform>/` source directory, not from `build/CommonBuildParameters.cmake`. This reaches the repository's `cmake/CommonBuildParameters.cmake`, keeping the project rules outside the shared submodule. Do not invoke the shared helper from another source directory without changing that caller-relative path; for any future redesign, prefer an explicit list-file-relative path. Put reusable cross-project build logic in cmaketemplate; keep project-specific rules in the project.

Use distinct out-of-source binary directories, for example `build/OSX/Debug/`, `build/iOS/Debug/`, `build/Linux/x86_64/Debug/`, and `build/Android/arm64-v8a/Debug/`. These are separate build environments sharing an unchanged source checkout. Do not require developers to delete platform-specific files from the checkout when switching build targets.

The page marks this section Required in its heading; it carries no separately labelled line.

### CPP-060 · CMake configuration and build-time generation

`origin=handbook` `classification=Required+Recommended` `applies=build,generated` `severity=Warning` `check=none` `manual=Read the CMake configuration for files it writes into the source checkout, and for generated output declared and produced at build time` `source=cpp:10.2` `exceptions=team-lead,compelling-reason`

Required: CMake configuration must not overwrite `.h`, `.hpp`, `.c`, or `.cpp` files in the source checkout to select a platform. Prefer existing platform implementations selected by the target. If a tool needs to generate code (for example, OpenAPI bindings, protocol buffers, or FFI wrappers), write reproducible output under the `build/` binary directory, declare its dependencies in CMake, and generate it at build time. A small `configure_file()` header is acceptable only when truly required by configuration and written to the binary directory.

Recommended: Precompiled headers (PCH) may improve build speed, but are not the platform abstraction. Test the same interface and the platform-specific implementations on each supported target.

### CPP-061 · Generated output is regenerated, never patched

`origin=handbook` `classification=Required` `applies=generated` `severity=Warning` `check=none` `manual=Read every changed generated file for a hand patch, and its generator inputs for the matching change` `source=cpp:10.2` `exceptions=team-lead`

Never manually patch generated output as the final fix. Update its schema, template, generator or configuration, then regenerate and test. Check in generated code only where a project explicitly requires it and verifies regeneration. The repository must build cleanly for one platform without changing sources needed by another.

## 11. Includes

### CPP-062 · Include paths and angle brackets

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read every include in the changed code for its path form and brackets` `source=cpp:11` `exceptions=team-lead`

Use project-root-relative paths for internal includes, except for the logical platform header selected through a target-specific include path in section 10 (such as `#include <platform.h>`).

```cpp
#include "base/logger.hpp"
#include "storage/face/readable.hpp"
```

Use angle-bracket includes for third-party and standard library headers.

```cpp
#include <spdlog/spdlog.h>
#include <boost/asio.hpp>
#include <string>
```

## 12. Tooling

### CPP-063 · Format before commit

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=clang-format:.clang-format` `manual=Confirm the check ran clean on the whole file` `source=cpp:12.1` `exceptions=team-lead`

All code shall be formatted before commit. The repository root contains `.clang-format` encoding the formatting rules from section 3 (Code Layout) and sections 8 and 9 (File Layout).

```
clang-format -i <file>           # apply formatting
clang-format --dry-run <file>    # check only
```

Most IDEs can be configured to run clang-format on save.

### CPP-064 · clang-tidy checks on new and modified code

`origin=handbook` `classification=Required` `applies=C++` `severity=Warning` `check=clang-tidy:.clang-tidy` `manual=Confirm the check ran clean on the new and modified code, and that every Recommended warning left standing has a reason` `source=cpp:12.2` `exceptions=team-lead`

The repository root contains `.clang-tidy` encoding the static analysis rules from sections 4 to 7. Each check is annotated as [Required] or [Recommended] and mapped to the corresponding standard section. Run:

```
clang-tidy <file> -- -std=c++17
```

For full project analysis, use the CMake-generated `compile_commands.json`:

```
cd build/OSX/Debug
cmake .. -G "Ninja" -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
ninja
run-clang-tidy -p .
```

Required checks should pass clean on new and modified code. Recommended checks may produce warnings; developers should address warnings where practical but are not required to clear all warnings in legacy files.

### CPP-065 · Build verification before commit

`origin=handbook` `classification=Required` `applies=C++,build` `severity=Warning` `check=none` `manual=Confirm the change record shows clang-format, clang-tidy on the changed files, a build without errors or warnings, and the tests run` `source=cpp:12.3` `exceptions=team-lead`

Before committing, always:

- Format with clang-format
- Run clang-tidy on changed files
- Build without errors or warnings
- Run tests

Use the repository's build instructions in `README.md` for platform-specific commands.

## Source coverage

| Source section | Requirement lines | Rules |
| --- | --- | --- |
| 1 | none | CPP-001 |
| 1.1 | none | CPP-002 |
| 2 | none | no requirement |
| 2.1 | 1 required | CPP-003 |
| 2.2 | 1 required | CPP-004 |
| 2.3 | 3 required, 1 recommended | CPP-005 |
| 3 | none | no requirement |
| 3.1 | 3 required | CPP-006, CPP-007 |
| 3.2 | 6 required | CPP-008 |
| 3.3 | 1 recommended | CPP-009 |
| 3.4 | 3 required | CPP-010 |
| 3.5 | 2 required | CPP-011 |
| 3.6 | 2 required | CPP-012 |
| 3.7 | 2 required | CPP-013 |
| 3.8 | 1 required | CPP-014 |
| 3.9 | 1 recommended | CPP-015 |
| 4 | none | no requirement |
| 4.1 | none | CPP-016 |
| 4.2 | 1 required | CPP-017 |
| 4.3 | 2 recommended | CPP-018 |
| 4.4 | 2 recommended | CPP-019 |
| 4.5 | 1 recommended | CPP-020 |
| 4.6 | 3 required, 2 recommended | CPP-021 |
| 4.7 | 2 required, 1 recommended | CPP-022 |
| 5 | none | no requirement |
| 5.1 | 1 required | CPP-023 |
| 5.2 | 2 required, 1 recommended | CPP-024, CPP-025 |
| 5.3 | 1 required | CPP-026 |
| 5.4 | 1 required | CPP-027 |
| 5.5 | 3 required, 1 recommended | CPP-028 |
| 5.6 | 1 recommended | CPP-029 |
| 5.7 | 1 recommended | CPP-030 |
| 5.8 | 2 recommended | CPP-031 |
| 5.9 | 1 required, 2 recommended | CPP-032 |
| 5.10 | 1 required | CPP-033 |
| 5.11 | 2 required | CPP-034 |
| 5.12 | 1 required, 2 recommended | CPP-035 |
| 5.13 | 4 recommended | CPP-036 |
| 5.14 | 1 recommended | CPP-037 |
| 5.15 | 1 required, 1 recommended | CPP-038 |
| 5.16 | 2 required | CPP-039 |
| 5.17 | 2 required | CPP-040 |
| 6 | none | no requirement |
| 6.1 | 4 required | CPP-041 |
| 6.2 | 1 required, 1 recommended | CPP-042, CPP-043 |
| 6.3 | 3 required, 1 recommended | CPP-044 |
| 6.4 | 1 recommended | CPP-045 |
| 6.5 | 2 required | CPP-046 |
| 7 | none | no requirement |
| 7.1 | 1 required | CPP-047 |
| 7.2 | 1 recommended | CPP-048 |
| 7.3 | 2 required | CPP-049 |
| 8 | none | no requirement |
| 8.1 | 1 required, 1 recommended | CPP-050 |
| 8.2 | 1 required, 1 recommended | CPP-051 |
| 8.3 | 1 required, 1 recommended | CPP-052 |
| 8.4 | 2 recommended | CPP-053 |
| 9 | none | no requirement |
| 9.1 | 1 required | CPP-054 |
| 9.2 | 2 required | CPP-055 |
| 9.3 | 1 required | CPP-056 |
| 10 | 2 required | CPP-057, CPP-058 |
| 10.1 | none | CPP-059 |
| 10.2 | 2 required, 1 recommended | CPP-060, CPP-061 |
| 11 | 2 required | CPP-062 |
| 12 | none | no requirement |
| 12.1 | none | CPP-063 |
| 12.2 | none | CPP-064 |
| 12.3 | none | CPP-065 |
| 13 | none | no requirement |
