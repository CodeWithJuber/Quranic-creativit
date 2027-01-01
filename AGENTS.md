# Working on this repository

This repository is one plugin, packaged for many AI agents from a single source.

- Edit only `plugin.json` (name, version, description, OpenAI listing) and `skills/`. The manifests under `.antigravity-plugin/`, `.claude-plugin/`, `.codex-plugin/`, `.kimi-plugin/`, `gemini-extension.json` and everything in `universal/` are generated.
- After any change run `python3 scripts/build.py`, then `python3 scripts/validate.py` and `python3 -B skills/furqan-review/scripts/test_check.py`.
- Each skill must work when installed alone. `references/anchors.md`, `references/loops.md` and the "Standard for all four posters" section are deliberate copies and must stay identical across skills.
- `skills/apply-workflow/references/guide.md`, the Mermaid files, posters and PDF are the author's source pack. Do not reword them.
- Never add an invented verse, hadith, quotation or test result to any skill or example.
- Do not add `GEMINI.md` or any other file an agent loads into every session. Guidance belongs in the skills, which load on demand.
