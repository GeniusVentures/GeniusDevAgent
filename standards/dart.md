# Dart / Flutter coding standards

This document is part of the GeniusDevAgent standards package; `coding-standards.md` is the entry point and holds the loading and precedence rules. Its source is the Dart / Flutter Coding Standards page of the GNUS.AI Software Engineering Handbook, Revision 1.0, July 2026, at https://docs.gnus.ai/technical-information/software-engineering-handbook/dart-coding-standards/. The page governs where this document and the page differ.

The page is a delta document against the C++ Coding Standards. In its words: everything not restated here applies unchanged — general principles (§1.1), comment discipline (§2), error handling philosophy (§7), and tooling expectations (§12). Where Dart idiom conflicts with the C++ rule, this document wins for Dart code. The primary reference is the official Dart style guide; Effective Dart is the baseline, and the page only records where the workspace deviates from it. Every requirement the page states has its own DART rule below; the C++ rules it does not restate live in the C++ document, so this document points to them by section and never restates them.

Rules keep the same classifications as the C++ standard: Required / Recommended. Required is mandatory and a deviation needs team-lead approval; Recommended is followed unless there is a compelling reason to deviate. Each rule's `classification` key carries the page's label or, where the page states a sentence without a label in mandatory words such as shall, require or always, the package's reading of that wording as Required; an unlabelled sentence without them is Recommended.

## 1. Scope

Applies to all Dart code in the workspace: Flutter apps (GeniusWallet, genius-tube UI), reusable packages under GeniusWallet/packages/, and generated-code templates that emit Dart. Every rule in this document carries `applies=Dart`.

## 2. Deltas from the C++ standard

Sections 2.1 to 2.6 are the deltas. Everything not restated in them applies unchanged from the C++ standard.

## 2.1 Bracing — Allman does not apply

### DART-001 · K&R same-line braces, not Allman

`origin=handbook` `classification=Required` `applies=Dart` `severity=Warning` `check=dart format:all` `manual=Confirm the check ran clean on the whole file` `source=dart:2.1` `exceptions=team-lead`

Required: Dart uses K&R / same-line braces (the dartfmt default), not Allman. This is the single biggest visual delta from the C++ standard. The page's example of the correct form:

```dart
// Dart — correct
if (isReady) {
  play();
} else {
  buffer();
}
```

The C++ Allman style (opening brace on its own line) is the incorrect form for Dart.

### DART-002 · Never hand-format around dartfmt

`origin=handbook` `classification=Required` `applies=Dart` `severity=Warning` `check=dart format:all` `manual=Confirm the check ran clean on the whole file` `source=dart:2.1` `exceptions=team-lead`

Required: Never hand-format around dartfmt. Run `dart format` (or have the IDE apply it) before commit. If dartfmt's output looks wrong, the code is too clever — simplify the code, not the formatter's output.

## 2.2 Naming

### DART-003 · Naming conventions

`origin=handbook` `classification=Required` `applies=Dart` `severity=Warning` `check=none` `manual=Read types, functions, methods, variables, parameters, fields, constants, files and packages against the table; confirm there is no m_ prefix and no k prefix` `source=dart:2.2` `exceptions=team-lead`

Dart has its own naming conventions; follow them rather than the C++ table. The page's table, whose Classification column makes every row Required:

| Construct | Style | Example | Classification |
| --- | --- | --- | --- |
| Types (classes, enums, typedefs, mixins, extensions) | PascalCase | PlaybackLease | Required |
| Functions, methods, variables, parameters | camelCase | resolveEntitlement() | Required |
| Members (fields) | camelCase, no prefix | nodeId | Required |
| Private members | leading `_` | _contentKey | Required |
| Constants (`const` / `static const`) | camelCase | defaultEpochLength | Required |
| Files and directories | snake_case | playback_lease.dart | Required |
| Packages | snake_case | genius_api | Required |

Deltas to note explicitly:

- No `m_` prefix. Dart marks privacy with a leading `_`, not scope with a prefix. A private field is `_nodeId`; a public one is `nodeId`.
- No `k` prefix on constants. Dart style is plain camelCase (`defaultEpochLength`, not `kDefaultEpochLength`).
- Functions are camelCase, where the C++ standard uses PascalCase.
- Files are snake_case, matching the C++ standard's file rule.

## 2.3 Types and null safety

### DART-004 · Sound null safety

`origin=handbook` `classification=Required` `applies=Dart` `severity=Critical` `check=none` `manual=Read for // @dart=2.x opt-outs, for late without an initializer in the constructor path, and for the ! operator; confirm nullable types are made honest instead of being asserted at use sites` `source=dart:2.3` `exceptions=team-lead`

Required: Sound null safety everywhere. No `// @dart=2.x` opt-outs, no `late` without an initializer in the constructor path, no `!` unless the alternative is measurably worse. Prefer making the type honest (nullable or not) over asserting at use sites.

### DART-005 · Immutable value types across the FFI boundary

`origin=handbook` `classification=Required` `applies=Dart` `severity=Warning` `check=none` `manual=Read view models and event and command structs that cross the FFI boundary for final fields and const constructors` `source=dart:2.3` `exceptions=team-lead`

Required: Prefer `final` fields and `const` constructors where the object is immutable — view models and event/command structs crossing the FFI boundary should be immutable value types.

### DART-006 · Records and sealed classes for typed envelopes

`origin=handbook` `classification=Recommended` `applies=Dart` `severity=Warning` `check=none` `manual=Read the command and event envelopes that mirror the C++ core's FFI structs for Dart 3 records or sealed classes` `source=dart:2.3` `exceptions=compelling-reason`

Recommended: Use Dart 3 records and sealed classes for the typed command/event envelopes that mirror the C++ core's FFI structs. Sealed classes give exhaustive `switch` checking for free.

## 2.4 Error handling

Mirrors C++ §7 with Dart mechanics.

### DART-007 · Convert FFI errors at the repository or facade layer

`origin=handbook` `classification=Required` `applies=Dart` `severity=Warning` `check=none` `manual=Read the repository and facade layer for the conversion of FFI error values into typed Dart results or typed exceptions; a raw FFI error struct reaching a widget is a finding` `source=dart:2.4` `exceptions=team-lead`

Required: Errors that cross the FFI boundary arrive as values (the GeniusTubeError-style struct via ffigen), not exceptions. Convert them to typed Dart results or throw typed exceptions at the repository/facade layer — widgets should never see raw FFI error structs.

### DART-008 · Typed exception classes

`origin=handbook` `classification=Required` `applies=Dart` `severity=Warning` `check=none` `manual=Read every throw for a typed exception class; a bare string or a generic Exception() instance is a finding` `source=dart:2.4` `exceptions=team-lead`

Required: Exceptions thrown in Dart use typed exception classes (`class EntitlementException implements Exception`), never bare strings or generic `Exception()` instances.

### DART-009 · Retryability comes from the core

`origin=handbook` `classification=Recommended` `applies=Dart` `severity=Warning` `check=none` `manual=Read for a hand-maintained Dart copy of the error taxonomy; retryability must come from the core's error-code functions via FFI` `source=dart:2.4` `exceptions=compelling-reason`

Recommended: Retryability comes from the core's error-code functions via FFI. Do not hand-maintain a Dart copy of the error taxonomy — the C++ core is the single source of truth.

## 2.5 Comments

Same as C++ §2 with Dart syntax, using Doxygen-style comments rather than dartdoc. Our documentation pipeline (gendoc-template) is Doxygen-based; the `///` dartdoc convention is not consumed by our tooling, so we standardize on Doxygen format for all workspace languages including Dart.

### DART-010 · Doxygen comments, not dartdoc

`origin=handbook` `classification=Required` `applies=Dart` `severity=Warning` `check=none` `manual=Read every file for a top-of-file Doxygen comment and every public API for a Doxygen block comment in the declaring file; a /// dartdoc comment is a finding` `source=dart:2.5` `exceptions=team-lead`

Required: Every file has a top-of-file Doxygen comment. Public APIs have Doxygen `/** ... */` block comments in the declaring file. Comments use Doxygen style rather than dartdoc, because the documentation pipeline is Doxygen-based. The page's example:

```dart
/**
 * @file playback_lease.dart
 * @brief Playback-lease resolution against the on-chain entitlement registry.
 */

/**
 * @brief Resolves the current holder's entitlement for [assetId] against the
 *        chain, returning a lease ready for playback.
 * @param assetId  The asset whose entitlement is being resolved.
 * @return A [Future] completing with the resolved [PlaybackLease].
 * @throws [EntitlementException] when ownership cannot be proven.
 */
Future<PlaybackLease> resolveEntitlement(String assetId) { ... }
```

### DART-011 · Inline comments

`origin=handbook` `classification=Recommended` `applies=Dart` `severity=Warning` `check=none` `manual=Read inline comments for the // form used in C++` `source=dart:2.5` `exceptions=compelling-reason`

Recommended: Inline comments use `//`, same as C++.

## 2.6 Flutter-specific rules

### DART-012 · Widgets contain no domain logic

`origin=handbook` `classification=Required` `applies=Dart` `severity=Warning` `check=none` `manual=Read every widget for protocol, ledger, DRM or CRDT logic and for state transitions; a widget only reads a view model, renders it and dispatches a typed command` `source=dart:2.6` `exceptions=team-lead`

Required: Widgets contain no protocol, ledger, DRM, or CRDT logic. A widget reads a view model, renders it, and dispatches a typed command. All state transitions happen in the C++ core and arrive as typed events.

### DART-013 · One approved state-management pattern

`origin=handbook` `classification=Required` `applies=Dart` `severity=Warning` `check=none` `manual=Read for the workstream's approved state-management pattern; in Cubit-based modules, flutter_bloc Cubit with immutable state and hydrated_bloc where persistence is needed, no new Riverpod, GetX or event-based Bloc code, and repository interfaces for data access` `source=dart:2.6` `exceptions=team-lead`

Required: Use the current application/workstream's approved state-management pattern consistently. For Genius AI Boss and its Cubit-based component templates, use `flutter_bloc` Cubit with immutable state and `hydrated_bloc` where persistence is needed. Do not introduce new Riverpod, GetX, or event-based Bloc code into Cubit-only modules. Keep widgets limited to display, user intent, and listening to state; use repository interfaces for data access. Legacy modules may need a planned migration; do not quietly add another state framework.

### DART-014 · Keep widgets small

`origin=handbook` `classification=Recommended` `applies=Dart` `severity=Warning` `check=none` `manual=Read build methods for more than a screen of code; a new widget must be extracted before that` `source=dart:2.6` `exceptions=compelling-reason`

Recommended: Keep widgets small; extract a new widget before a build method exceeds a screen of code, same spirit as the C++ function-size rule.

### DART-015 · const constructors on widgets

`origin=handbook` `classification=Recommended` `applies=Dart` `severity=Warning` `check=none` `manual=Read widget constructors for const wherever possible` `source=dart:2.6` `exceptions=compelling-reason`

Recommended: `const` constructors on widgets wherever possible — it is the cheapest Flutter performance win and costs nothing.

## 3. Generated Dart

### DART-016 · Do not hand-edit generated files

`origin=handbook` `classification=Required` `applies=Dart,generated` `severity=Warning` `check=none` `manual=Read every changed generated file for a matching change to its source schema, template, generator or configuration, and confirm it carries source-schema and generator-version information where the generator supports it` `source=dart:3` `exceptions=team-lead`

FFI bindings and schema-driven Dart are generated (ffigen / Jinja2). Required: Do not hand-edit generated files. Change the source schema, template, generator, or configuration, then regenerate. Prefer outputs in isolated build directories rather than the shared source checkout. A project may commit generated output only when its published workflow explicitly requires it and CI proves that the committed output matches the generator and sources. Generated files must carry source-schema and generator-version information where the generator supports it. Domain behavior belongs in separately owned services, never in generated clients.

## 4. Tooling

### DART-017 · Static analysis is Required-clean

`origin=handbook` `classification=Required` `applies=Dart` `severity=Warning` `check=dart analyze:flutter_lints` `manual=Confirm the check ran clean on the whole file and that analysis_options.yaml at the package root includes package:flutter_lints/flutter.yaml` `source=dart:4` `exceptions=team-lead`

Required. The page's tooling table, whose dart analyze row is marked "Required-clean":

| Tool | Purpose |
| --- | --- |
| `dart format` | Formatting — run before commit, no config debates |
| `dart analyze` (analysis_options.yaml with package:flutter_lints) | Static analysis — Required-clean |
| `flutter test` | Unit/widget tests |
| `ffigen` | FFI binding regeneration (driven by CMake stamp targets) |

`analysis_options.yaml` lives at the package root and includes `package:flutter_lints/flutter.yaml`. `dart analyze` must be clean under that configuration.

### DART-018 · Lint deviations carry an inline reason

`origin=handbook` `classification=Required` `applies=Dart` `severity=Warning` `check=none` `manual=Read every // ignore: comment for the lint name and a reason on the same line` `source=dart:4` `exceptions=team-lead`

Required: Deviations from a lint require a `// ignore: <lint>` comment with a reason on the same line — same discipline as the C++ standard's clang-tidy suppression rule.

## 5. References

The page lists its references: Effective Dart, the baseline this document deltas from; the C++ Coding Standards, the parent document; and GeniusWallet/packages/genius_api/, the reference package structure and ffigen consumption pattern.

## Source coverage

| Source section | Requirement lines | Rules |
| --- | --- | --- |
| 1 | none | no requirement |
| 2 | none | no requirement |
| 2.1 | 2 required | DART-001, DART-002 |
| 2.2 | none | DART-003 |
| 2.3 | 2 required, 1 recommended | DART-004, DART-005, DART-006 |
| 2.4 | 2 required, 1 recommended | DART-007, DART-008, DART-009 |
| 2.5 | 1 required, 1 recommended | DART-010, DART-011 |
| 2.6 | 2 required, 2 recommended | DART-012, DART-013, DART-014, DART-015 |
| 3 | none | DART-016 |
| 4 | none | DART-017, DART-018 |
| 5 | none | no requirement |
