---
status: active
---
# Principles

Non-negotiables for every change to speck. Agents must follow them.

1. **Markdown is the source of truth.** Anything speck writes besides the docs
   (such as `.speck/index.jsonl`) can be deleted and rebuilt.
2. **Readable first.** A format rule that makes the docs harder for a human to read
   needs an ADR.
3. **Layer order.** Build the data model, then logic, then interface. Lower layers never import
   higher ones (CONV-CODE-001).
4. **Predictable CLI.** Results on stdout, diagnostics on stderr, `--json` everywhere,
   exit codes 0 success / 1 failure / 2 usage error (CONV-CODE-003).
5. **No surprises.** Commands that write files support `--dry-run` and never overwrite
   an existing file.
6. **Small.** Prefer the standard library. Each new dependency needs a reason in an ADR.
