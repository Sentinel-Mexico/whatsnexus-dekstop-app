# Token Economy Governor — Architectural & Syntax Reference

## 1. Dense Structural Matrix (DSM) Specification
`.agent/TOPOLOGY_MATRIX.md` encodes the entire repository topology into single-line records:
`- path [lang] :: purpose | exp:[C:Class, F:fn] | out-> target(mechanism) | in<- source(mechanism) | !broken:[target]`

### Connection Mechanisms (`via`)
- `imp[SymA,SymB]`: Explicit symbol or module import.
- `inh[BaseClass]`: Cross-file class inheritance or interface implementation.
- `call[fnName]`: AST-verified cross-module function or method invocation.
- `reexp[*]`: Barrel re-export (`index.ts` / `__init__.py`).
- `dyn`: Dynamic runtime import (`import()` / `require()`).
- `src`: Shell script source inclusion (`source` / `.`).

## 2. Output Syntax Density Profiles
Managed via `economy_engine.py --profile <name>` and stored in `.agent/syntax-profile.json`:
- **`standard`**: Full conversational grammar.
- **`streamlined`**: Eliminates pleasantries, hedging, and filler transitions; preserves standard sentence structure.
- **`telegraphic` (Default)**: Verdict-first (`[target] [action/state] [cause]. [next step]`), drops optional articles, zero inter-tool chatter, surgical code diffs (~40–65% output token reduction).
- **`atomic`**: Maximum structural density; pure technical fragments and single-pass tokens.
- **`symbolic`**: Ultra-compact symbolic and ideographic density while keeping all identifiers, code, paths, numbers, and API names verbatim.

## 3. Content-Addressed Recovery Vault (`.agent/recovery-vault/`)
Every `--exec-digest` command execution and `--shrink-doc` document compaction archives the byte-exact original stream under a 12-character SHA-256 key (`vault:<id>`). Agents retrieve exact line ranges on demand via `--restore <id> --span <start-end>`.
