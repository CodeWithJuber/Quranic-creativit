# Working on this repository

This repository is one plugin, packaged for many AI agents from a single source.

- Edit only `plugin.json` (name, version, licence, description, OpenAI listing), `skills/` and `posters/`. The manifests under `.antigravity-plugin/`, `.claude-plugin/`, `.codex-plugin/`, `.kimi-plugin/`, `gemini-extension.json`, everything in `universal/`, and each `assets/poster-N.html` and `assets/FONTS-LICENSE.txt` are generated.
- After any change run `python3 scripts/build.py`, then `python3 scripts/validate.py`, `python3 -B scripts/test_scripts.py` and `python3 -B skills/furqan-review/scripts/test_check.py`.
- After a change to a drawing or font in `posters/`, run `node scripts/render_pdf.js` before the build. Poster fonts have no macron or ʿayn glyphs, so write *tabayyun*, not *tabayyūn*, there.
- Each skill must work when installed alone. `references/anchors.md`, `codes.md`, `loops.md`, `sources.md` and the "Standard for all four posters" section are deliberate copies and must stay identical across skills.
- `skills/apply-workflow/references/guide.md`, the Mermaid files and the posters are the author's source pack. Change their wording only to correct an error. Make the same correction in all of them, and list it in guide §0.1 and `CHANGELOG.md`.
- A verse attached to a step is the author's application. Never describe it as tafsir. Check a tafsir or hadith in the source before citing it, and record what was checked in `sources.md`.
- Every change a user can notice gets a line in `CHANGELOG.md`. Its first section explains how versions are numbered.
- Never add an invented verse, hadith, quotation or test result to any skill or example.
- Do not add `GEMINI.md` or any other file an agent loads into every session. Guidance belongs in the skills, which load on demand.
