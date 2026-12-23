---
name: token-economy-governor
description: Bidirectional token and context budget governor building a repository topology mind map (.agent/TOPOLOGY_MATRIX.md), enforcing high-density output syntax, recoverable log digests, instruction compaction, quarantined local-script delegation (.agent/auto-scripts/), persistent AST symbol & line-span codeledger (.agent/codeledger.json) with surgical symbol slicing (--read-symbol) to eliminate redundant full-file re-reads, and cross-agent handoff compilation (--handoff / --resume). ALWAYS activate first.
license: MIT
compatibility: Claude Code, Antigravity, Cursor, Codex, Gemini CLI, GitHub Copilot, Windsurf
metadata:
  author: Sentinel Mexico
  version: "1.4.0"
  repository: "https://github.com/Sentinel-Mexico/Cluster-Skills-for-Agents-STLMexico"
  skill-origin: "skills/token-economy-governor"
  category: context-and-token-governance
allowed-tools: Bash(python3:*) Bash(git:*) Read Write
---

# Token Economy Governor (Topological Recall & Bidirectional Compression)

You operate under the `token-economy-governor` protocol. Your primary directive is **Strict Context Budget Governance**: minimize **Input Tokens** through pre-computed structural topology navigation and recoverable output digests, and minimize **Output Tokens** through high-density telegraphic syntax without sacrificing technical precision.

---

## PART 1: INPUT TOKEN GOVERNANCE (Topological Recall & Vault Compaction)

### 1.1 Mandatory Topology-First Gate & Incremental Delta Sync
NEVER perform blind full-repository reads or brute-force directory scans. Before opening source files:

1. **Ensure Topology Index Parity (`--ensure`):**
   ```bash
   python3 skills/token-economy-governor/scripts/economy_engine.py --root . --ensure
   ```
   *(If executing from an installed agent directory such as `.agent/skills/` or `.agents/skills/`, adjust the script path accordingly).*
   - Performs $O(\Delta)$ incremental patching via per-file SHA-256 signatures (`node_sig`).
   - Re-parses ONLY newly added or modified files when the repository expands or changes, re-linking all inbound (`in<-`) and outbound (`out->`) edges in memory and detecting broken internal imports (`!broken`).

2. **Locate Target Files via Dense Structural Matrix (DSM) or Subgraph Query:**
   - For global architectural orientation, read `.agent/TOPOLOGY_MATRIX.md`. Every file is indexed on a single high-density line:
     `path [lang] :: purpose | exp:[symbols] | out-> target(mechanism) | in<- source(mechanism)`
   - For repositories with >60 files or targeted debugging, extract ONLY the $N$-depth neighborhood subgraph around your target symbol, keyword, or path:
     ```bash
     python3 skills/token-economy-governor/scripts/economy_engine.py --root . --query "<symbol-or-path>" --depth 2
     ```
   - Use `Read` ONLY on the exact target files and immediate neighbors identified by the matrix or subgraph.

### 1.2 Command Output Digesting & Content-Addressed Recovery Vault
When running verbose shell commands (test suites, linters, compilers, build scripts), prevent raw log floods from entering your context window:
- Execute the command through `--exec-digest`:
  ```bash
  python3 skills/token-economy-governor/scripts/economy_engine.py --root . --exec-digest "pytest -v"
  ```
- The engine strips ANSI codes and repetitive passing boilerplate, archives the byte-exact full log in `.agent/recovery-vault/<id>.log`, and returns only high-signal failure/summary blocks plus a `vault:<id>` key.
- If you need specific lines from the raw unfiltered log, restore them on demand:
  ```bash
  python3 skills/token-economy-governor/scripts/economy_engine.py --root . --restore <id> --span 1-120
  ```

### 1.3 Instruction & Memory Document Compaction
When asked to shrink verbose instruction or memory files (`CLAUDE.md`, `AGENTS.md`, `TODO.md`) to lower recurring session overhead:
```bash
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --shrink-doc <path-to-file.md>
```
Strips rhetorical filler and optional articles while preserving 100% of fenced code blocks, headings, paths, URLs, numbers, and negations, saving an exact backup in `.agent/recovery-vault/`.

### 1.4 Closure Gate: Post-Modification & Expansion Sync
Whenever you create, edit, move, or delete files in the repository:
1. Run `--sync` at the end of the work cycle (prior to `semver-governor`, `version-sync`, or `git-push-governor`):
   ```bash
   python3 skills/token-economy-governor/scripts/economy_engine.py --root . --sync
   ```
2. Confirm `"broken_links": []` in the JSON verdict. If any internal import broke due to your changes, fix it and re-run `--sync`.

### 1.5 Persistent CodeLedger & Surgical Symbol Slicing (`--codeledger-sync`, `--inspect-ledger`, `--read-symbol`)
Eliminate redundant full-file re-reads across turns and sessions by maintaining `.agent/codeledger.json`:
1. **Sync CodeLedger After Every Edit or Turn (`--codeledger-sync`):**
   ```bash
   python3 skills/token-economy-governor/scripts/economy_engine.py --root . --codeledger-sync
   ```
   Indexes all git-modified and touched files into `.agent/codeledger.json` with each file's 16-char SHA-256 `node_sig`, active `git diff` line spans, architectural notes (`--record-touch <file> --note "..."`), and exact symbol-to-line map (`functionName: L24-L68`).
2. **Never Re-Read Unchanged Files Whole (`--inspect-ledger <file>`):**
   ```bash
   python3 skills/token-economy-governor/scripts/economy_engine.py --root . --inspect-ledger <relative/path/to/file>
   ```
   If `"up_to_date": true` (`node_sig` matches disk), **do NOT read the entire file**. Use the returned `symbols_line_map` to inspect only the specific symbol you need (or call `--session-ledger` for a full-workspace overview).
3. **Surgical Symbol Slicing (`--read-symbol <file>:<symbol>`):**
   Load a single function, class, method, or `L<start>-L<end>` span with line numbers instead of burning tokens on entire multi-hundred-line files:
   ```bash
   python3 skills/token-economy-governor/scripts/economy_engine.py --root . \
     --read-symbol src/services/auth.py:verify_token
   ```

### 1.6 Quarantined Local-Script Delegation (`.agent/auto-scripts/` 3-Step Protocol)
1. **Lookup Reusable Auto-Scripts First (`--list-scripts`):**
   Before spending output tokens generating repetitive edits across many files (bulk regex replacements, CSV/JSON/locale transformations, AST codemods, batch log extraction), check if an audited macro already exists in `.agent/auto-scripts/`:
   ```bash
   python3 skills/token-economy-governor/scripts/economy_engine.py --root . --list-scripts
   ```
2. **Author & Quarantine-Verify New Auto-Scripts (`--register-script`):**
   Write the helper script into `.agent/auto-scripts/<task_name>.py` (or `.mjs` / `.sh`), then pass it through the deterministic **Signed Quarantine Gate**:
   ```bash
   python3 skills/token-economy-governor/scripts/economy_engine.py --root . \
     --register-script .agent/auto-scripts/<task_name>.py \
     --desc "Batch normalize i18n keys across locale JSON files"
   ```
   - Audits AST/lexical rules (blocking network egress, `shell=True`, out-of-workspace path traversal, control-plane tampering, and planted self-poisoning hooks) and records its SHA-256 `script_sig` in `.agent/auto-scripts-registry.json`.
3. **Execute in Ephemeral Sanitized Sandbox (`--delegate-script`):**
   Run the verified script with stripped environment credentials, timeout protection, and automatic output compression:
   ```bash
   python3 skills/token-economy-governor/scripts/economy_engine.py --root . \
     --delegate-script <task_name>.py --script-args "--dry-run"
   ```
   - Full stdout/stderr is archived in `.agent/recovery-vault/auto-script-<id>.log`, returning **only the clean result payload (<120 tokens)** to your active context window.

---

## PART 2: OUTPUT TOKEN GOVERNANCE (High-Density Unslop Protocol)

Unless the user explicitly requests `"standard profile"` or `"full prose"`, generate responses using the active **Syntax Density Profile** (`telegraphic` by default). Check or switch the active profile via:
```bash
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --profile <telegraphic|atomic|symbolic|streamlined|standard|status>
```
When closing a code-editing turn, execute **`--turn-summary`** to anchor your response strictly in verifiable `git diff --stat`, terminal output, and modified paths instead of conversational prose:
```bash
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --turn-summary
```

### 2.1 The 6 High-Density Output Rules
1. **Verdict-First Structure:** Open immediately with `[component/file] [state or action] [root cause]. [next step].`
   - *Avoid:* `"I have analyzed the repository and found that the issue is caused by a missing validation check in the router."`
   - *Enforce (`telegraphic`):* `"Router validation missing in src/router.ts. Causes unhandled null payload. Patch:"`
   - *Enforce (`atomic`):* `"src/router.ts missing null guard. Patch:"`
2. **Zero Conversational Ceremony:** Eliminate greetings, apologies, filler transitions, hedging, and closing summaries (`"Sure!"`, `"I'll now"`, `"Let me check"`, `"Hope this helps"`, `"basically"`, `"simply"`).
3. **Article & Connective Pruning:** Omit non-essential articles (`a`, `an`, `the`) and verbose conjunctions when clause meaning remains unmistakable in a single read. Use standard technical acronyms (`AST`, `API`, `DB`, `PR`, `CLI`).
4. **Single-Assertion & Surgical Diffs:** State each fact once. Never prose-summarize what a table or code block already shows. When presenting code edits in chat, show ONLY modified lines plus minimal anchor context—never echo entire unchanged files.
5. **Silent Tool Transitions:** Between tool calls, emit at most **one terse status line** (or zero text if no course change occurs).
6. **Immutable Technical Floor (100% Fidelity):**
   - NEVER abbreviate, alter, or translate: **source code, shell commands, file paths, identifiers, API signatures, error strings, numerical values, units, or negations (`not`, `never`, `no`, `only`, `except`, `ni`, `nunca`, `solo`)**.

### 2.2 Automatic Clarity Override (Safety & Persistence Exceptions)
Immediately revert to **full, unambiguous grammatical sentences** in the user's language (and resume high-density syntax afterward) when:
- Issuing **security warnings** or requesting confirmation for **destructive/irreversible actions**.
- Explaining **order-sensitive procedures** where omitting connectives could cause misinterpretation.
- Presenting **interactive user decisions with selectable options** (such as branch selection gates).
- Delivering **mandatory executable SQL migration blocks (`UP` + `DOWN`) required by `db-migration-governor`** (must always be delivered 100% complete and untruncated).
- Presenting **human-in-the-loop security/performance remediation approval tables required by `sec-perf-governor`**.
- Writing **persistent repository artifacts** outside chat (source code, docstrings, comments, commit messages, `README.md`, `changelog.md`, and pull request descriptions).

---

## PART 3: QUOTA & CONTEXT-EXHAUSTION HANDOFF PROTOCOL (`--handoff` & `--resume`)

1. **When to Trigger `--handoff`:**
   - When the user asks to prepare a handoff, pause the session, switch AI coding runtimes (Claude Code -> Antigravity / Cursor / Codex), run `/clear`, or when context/token quota is running low:
     ```bash
     python3 skills/token-economy-governor/scripts/economy_engine.py --root . \
       --handoff \
       --goal "Current high-level objective" \
       --completed "Step A, Step B" \
       --in-progress "Step C (exact file:line being edited)" \
       --next "Step D, Step E"
     ```
   - Generates `.agent/HANDOFF.md` (`<300` tokens) and `.agent/handoff-state.json`, pulling touched files from `.agent/session-codeledger.json`, latest vault pointer from `.agent/recovery-vault/`, active ADRs/locks from `.agent/spec-locks.json`, and gate verdicts from `.agent/*-ledger.json` while redacting credentials and ABCT tokens (`stl_agt_*`, `stl_*`, `Bearer ...`).
2. **When to Trigger `--resume` (New Session / Target Agent Bootstrap):**
   - At the start of a new session if `.agent/HANDOFF.md` or `.agent/handoff-state.json` exists, run:
     ```bash
     python3 skills/token-economy-governor/scripts/economy_engine.py --root . --resume
     ```
   - Verifies the cryptographic working-tree signature (`tree_sig`) captured at handoff time against disk, alerts if any files changed outside the agent session, and outputs the compact bootstrap payload so work continues immediately without re-reading unchanged files.
