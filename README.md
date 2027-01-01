# Quranic Creativity

A plugin for AI agents based on the *Quranic Creativity, Imagination & Reasoning* diagram pack. Give it a question or a draft in your own words. Ask for a short answer, a guided conversation or a full review. No special syntax is required.

It is one set of four skills, packaged so the same repository installs in Claude, ChatGPT and Codex, Gemini and Antigravity, Kimi, GitHub Copilot, Grok Build and any other agent that reads Agent Skills.

| Start with | Try saying |
|---|---|
| [Apply the workflow](skills/apply-workflow/SKILL.md) | “Design a way to return overdue books privately at our mosque. Give me a sign I could print and a small trial.” |
| [Creative workshop](skills/creative-workshop/SKILL.md) | “Hinglish mein ek original kahani likho. Bachcha afwaah forward karne se pehle uski jaanch karta hai.” |
| [Furqan review](skills/furqan-review/SKILL.md) | “Does the three-pass rule come from an ayah or from this model? Check the source.” |
| [Learning loops](skills/learning-loops/SKILL.md) | “Returns went from 6 of 10 to 9 of 18. What improved, what remains uncertain and what should we measure next?” |

## Install

| Agent | How |
|---|---|
| **Claude Code** | `/plugin marketplace add CodeWithJuber/Quranic-creativit` then `/plugin install quranic-creativity@quranic-creativity` |
| **Claude app** (claude.ai, desktop, Cowork) | Plugins → Add → Add marketplace, enter `CodeWithJuber/Quranic-creativit` and add the plugin. Or Add → Upload plugin with the plugin ZIP |
| **ChatGPT** | Plugins → Add, then upload the plugin ZIP |
| **Codex CLI** | `codex plugin marketplace add CodeWithJuber/Quranic-creativit` then `codex plugin add quranic-creativity@quranic-creativity` |
| **Google Antigravity** (app and `agy` CLI) | `agy plugin install https://github.com/CodeWithJuber/Quranic-creativit` |
| **Gemini CLI** | `gemini extensions install https://github.com/CodeWithJuber/Quranic-creativit` |
| **Gemini app** | Customize → Skills, then upload each folder under `skills/` as a skill. Upload works on the web and in the Mac app |
| **Kimi Code** | Inside Kimi run `/plugins install https://github.com/CodeWithJuber/Quranic-creativit` |
| **Kimi Work** (desktop app) | Give the built-in Plugin Builder this repository's link, then install from Plugins → Personal |
| **GitHub Copilot CLI** | `copilot plugin marketplace add CodeWithJuber/Quranic-creativit` then `copilot plugin install quranic-creativity@quranic-creativity` |
| **Grok Build / Cursor** | Import this repository as a team marketplace (Dashboard → Plugins & MCPs → New marketplace → Import from a repository), or copy it to `~/.cursor/plugins/local/quranic-creativity` |
| **Any other agent** (OpenCode, Amp, Goose, Windsurf and more) | `npx skills add CodeWithJuber/Quranic-creativit` |
| **Chat apps with no plugin or skill support** (custom GPT, Claude Project and similar) | Paste [`universal/instructions.md`](universal/instructions.md) as the instructions and attach [`universal/knowledge.md`](universal/knowledge.md) as a file |

The plugin ZIP is `dist/quranic-creativity-1.0.0.zip`. `python3 scripts/build.py` writes it, along with one ZIP per skill in `dist/skills/`.

Use one method per agent. Installing the plugin and also adding the skills separately shows every skill twice.

After installing, just ask. To pick a skill yourself, name it, for example “use the furqan-review skill on this claim”.

### What was tested

The install was run end to end on 1 January 2027 from a local copy of this repository with Claude Code 2.1.358, Codex CLI 0.180.0, GitHub Copilot CLI 1.0.129, Gemini CLI 0.74.1 and Antigravity CLI 1.6.7. Each one loaded all four skills. The skills also pass the Agent Skills reference validator and are found by the `skills` CLI.

`agy plugin validate --strict` reports two warnings. Both are on files that Antigravity’s documentation lists as expected in a repository shared between agents: the root `plugin.json`, which `.antigravity-plugin/plugin.json` overrides there, and `AGENTS.md`, which holds contributor notes and is not meant to load as a rule.

Kimi Code 2.9.1 needs a signed-in account to install a plugin, so its manifest was checked against the schema in the Kimi CLI source and not installed. The uploads to ChatGPT, the Claude app and the Gemini app, Kimi Work and Grok Build all need an account and were not run. Their steps follow each product’s documentation.

## Read the diagrams

The [original four-page PDF](skills/apply-workflow/assets/posters.pdf) and [full guide](skills/apply-workflow/references/guide.md) are unchanged. Open any of the four zoom views in a browser.

1. [Master workflow](skills/apply-workflow/assets/poster-1.html)
2. [Imagination and the creative workshop](skills/creative-workshop/assets/poster-2.html)
3. [Furqan review](skills/furqan-review/assets/poster-3.html)
4. [Personal, knowledge and community loops](skills/learning-loops/assets/poster-4.html)

The eight original Mermaid files live beside the corresponding skill under references. The source guide describes the larger diagram archive. This plugin omits duplicate image exports, individual PDF pages and the browser launch configuration. The icon comes from the supplied master poster.

## How to interpret the result

The guide draws together scripture, tafsir, philosophical accounts and the author’s own workflow. Those layers carry different authority. A design can be useful while its claimed effect remains untested. The plugin keeps the estimate distinct from the work, and distinguishes an open question from a rejected claim. The [reading notes](skills/apply-workflow/references/anchors.md) flag an issue with the guide’s 17:36 transliteration and give links to ten verse pages. The rest of the source pack has not undergone a full scholarly audit. Seek qualified guidance on disputed personal religious rulings.

The plugin runs through instructions and supplied reference files. It adds no external server, account connection, persistent case database or scheduled monitoring. Checking a new quotation or changing factual claim requires an accessible source. The [optional local checker and tests](skills/furqan-review/references/routes.md) evaluate the consistency of supplied classifications. They cannot decide whether an underlying claim is true.

## Maintain

Edit two things only: [`plugin.json`](plugin.json) and the files under [`skills/`](skills). Everything else that an agent reads is generated from them.

```sh
python3 scripts/build.py      # regenerate manifests, universal/ and dist/
python3 scripts/validate.py   # check manifests, skills, links and generated files
python3 -B skills/furqan-review/scripts/test_check.py
```

| File | Read by |
|---|---|
| `plugin.json` | Codex, ChatGPT, Copilot CLI, Grok Build and other clients of the open [Agent Plugins](https://agent-plugins.org/specification) format |
| `.codex-plugin/plugin.json` | Older Codex versions |
| `.claude-plugin/plugin.json` | Claude Code and the Claude app |
| `.claude-plugin/marketplace.json` | Marketplace commands in Claude Code, the Claude app, Codex and Copilot CLI |
| `.antigravity-plugin/plugin.json` | Google Antigravity |
| `gemini-extension.json` | Gemini CLI |
| `.kimi-plugin/plugin.json` | Kimi Code |
| `skills/` | Every agent. Each skill follows the [Agent Skills](https://agentskills.io) format |
| `universal/` | Chat apps that take pasted instructions |

To release a new version, change `version` in `plugin.json` and run the build.
