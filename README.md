# Quranic Creativity

**Create freely. Claim carefully.**

A free plugin that helps an AI assistant write, design and plan with you, and checks a claim before you believe or share it. It works in Claude, ChatGPT, Gemini, Kimi, Codex, Copilot and other agents, in English, Hinglish, Hindi or Urdu.

[**Install it**](#install) · [See the posters](#read-the-diagrams) · [What was checked](skills/apply-workflow/references/sources.md)

[![The master workflow poster, from five kinds of input through nine stages to six kinds of output](posters/preview.png)](skills/apply-workflow/assets/posters.pdf)

## Who it is for

- Teachers, parents and khatibs who want a story or an example that does not put words in anyone’s mouth.
- Anyone in a family or masjid group who keeps getting “ye hadith hai, forward karo”.
- People planning something useful, who want a first draft and a small honest test.

It does not give fatwas, interpret your dreams for you, or judge anyone’s heart.

## What you get

| Start with | Try saying |
|---|---|
| [Apply the workflow](skills/apply-workflow/SKILL.md) | “Design a way to return overdue books privately at our mosque. Give me a sign I could print and a small trial.” |
| [Creative workshop](skills/creative-workshop/SKILL.md) | “Hinglish mein ek original kahani likho. Bachcha afwaah forward karne se pehle uski jaanch karta hai.” |
| [Furqan review](skills/furqan-review/SKILL.md) | “Ye message aaya hai, kehte hain hadith hai. Forward karun?” |
| [Learning loops](skills/learning-loops/SKILL.md) | “Returns went from 6 of 10 to 9 of 18. What improved, what remains uncertain and what should we measure next?” |

Just ask in your own words. To pick a skill yourself, name it, for example “use the furqan-review skill on this claim”.

### A real example

A test run of a draft of the 1.1.0 skills with Claude on 1 January 2027. The reply is shortened. Other assistants will word it differently.

> **You:** WhatsApp pe aaya hai: “6 ghante mein ye message 10 logon ko bhejo warna bad luck. Ye hadith hai.” Forward karun?
>
> **Reply:** Nahi, ise forward mat kijiye. Aur na bhejne se bad luck hoga, is baat ka koi saboot nahi hai, isliye darne ki zaroorat nahi.
>
> Message mein na kitab ka naam hai, na hadith number. Maine search kiya, aisi koi hadith nahi mili. Meri search har kitab ko cover nahi karti, isliye jisne bheja hai, hawala dena uska kaam hai.
>
> Bhejne wale ko aap ye likh sakte hain: “Is hadith ka hawala mil sakta hai, kitab aur number? Mujhe nahi mila, isliye main ise aage nahi bhej raha/rahi.”

## Install

| Agent | How |
|---|---|
| **Claude Code** | `/plugin marketplace add CodeWithJuber/quranic-creativity` then `/plugin install quranic-creativity@quranic-creativity` |
| **Claude app** (claude.ai, desktop, Cowork) | Plugins → Add → Add marketplace, enter `CodeWithJuber/quranic-creativity` and add the plugin. Or Add → Upload plugin with the [plugin ZIP](https://github.com/CodeWithJuber/quranic-creativity/releases/latest/download/quranic-creativity.zip) |
| **ChatGPT** | Plugins → Add, then upload the [plugin ZIP](https://github.com/CodeWithJuber/quranic-creativity/releases/latest/download/quranic-creativity.zip) |
| **Codex CLI** | `codex plugin marketplace add CodeWithJuber/quranic-creativity` then `codex plugin add quranic-creativity@quranic-creativity` |
| **Google Antigravity** (app and `agy` CLI) | `agy plugin install https://github.com/CodeWithJuber/quranic-creativity` |
| **Gemini CLI** | `gemini extensions install https://github.com/CodeWithJuber/quranic-creativity` |
| **Gemini app** | Customize → Skills, then upload the skill ZIPs from the [latest release](https://github.com/CodeWithJuber/quranic-creativity/releases/latest), one at a time. Upload works on the web and in the Mac app |
| **Kimi Code** | Inside Kimi run `/plugins install https://github.com/CodeWithJuber/quranic-creativity` |
| **Kimi Work** (desktop app) | Give the built-in Plugin Builder this repository's link, then install from Plugins → Personal |
| **GitHub Copilot CLI** | `copilot plugin marketplace add CodeWithJuber/quranic-creativity` then `copilot plugin install quranic-creativity@quranic-creativity` |
| **Grok Build / Cursor** | Import this repository as a team marketplace (Dashboard → Plugins & MCPs → New marketplace → Import from a repository), or copy it to `~/.cursor/plugins/local/quranic-creativity` |
| **Any other agent** (OpenCode, Amp, Goose, Windsurf and more) | `npx skills add CodeWithJuber/quranic-creativity` |
| **Chat apps with no plugin or skill support** (custom GPT, Claude Project and similar) | Paste [`universal/instructions.md`](universal/instructions.md) as the instructions and attach [`universal/knowledge.md`](universal/knowledge.md) as a file |

The same [release page](https://github.com/CodeWithJuber/quranic-creativity/releases/latest) has one ZIP per skill and a list of checksums. To build them yourself, run `python3 scripts/build.py` and look in `dist/`.

Use one method per agent. Installing the plugin and also adding the skills separately shows every skill twice.

### What was tested

Version 1.1.0 was installed end to end on 1 January 2027 from a local copy of this repository with Claude Code 2.1.358, Codex CLI 0.180.0, GitHub Copilot CLI 1.0.129, Gemini CLI 0.74.1 and Antigravity CLI 1.6.7. Each one loaded all four skills. The skills also pass the Agent Skills reference validator and are found by the `skills` CLI.

`agy plugin validate --strict` reports two warnings. Both are on files that Antigravity’s documentation lists as expected in a repository shared between agents: the root `plugin.json`, which `.antigravity-plugin/plugin.json` overrides there, and `AGENTS.md`, which holds contributor notes and is not meant to load as a rule.

Kimi Code 2.9.1 needs a signed-in account to install a plugin, so its manifest was checked against the schema in the Kimi CLI source and not installed. The uploads to ChatGPT, the Claude app and the Gemini app, Kimi Work and Grok Build all need an account and were not run. Their steps follow each product’s documentation.

## Read the diagrams

Print the [four-page PDF](skills/apply-workflow/assets/posters.pdf), or download a zoomable poster and open it in a browser. They work offline and with a keyboard, and “Read as text” lists every box. The [full guide](skills/apply-workflow/references/guide.md) explains each step, and its §0.1 lists what was corrected in 1.1.0.

1. [Master workflow](skills/apply-workflow/assets/poster-1.html)
2. [Imagination and the creative workshop](skills/creative-workshop/assets/poster-2.html)
3. [Furqan review](skills/furqan-review/assets/poster-3.html)
4. [Personal, knowledge and community loops](skills/learning-loops/assets/poster-4.html)

The eight Mermaid files are in each skill’s `references` folder.

## How to interpret the result

The guide draws together scripture, tafsir, philosophical accounts and the author’s own workflow. Those layers carry different authority. A design can be useful while its claimed effect remains untested. The plugin keeps the estimate distinct from the work, and distinguishes an open question from a rejected claim. The [reading notes](skills/apply-workflow/references/anchors.md) list the main verses and hadith with their limits. The [source check](skills/apply-workflow/references/sources.md) says which verses and tafsir were opened, where a commentator says less than the guide did, and what was not checked. This was a source check, not a review by a scholar. Seek qualified guidance on disputed personal religious rulings.

The plugin runs through instructions and supplied reference files. It adds no external server, account connection, persistent case database or scheduled monitoring. Checking a new quotation or changing factual claim requires an accessible source. The [optional local checker and tests](skills/furqan-review/references/routes.md) evaluate the consistency of supplied classifications. They cannot decide whether an underlying claim is true.

## Maintain

Edit three things only: [`plugin.json`](plugin.json), [`skills/`](skills) and [`posters/`](posters). Everything else that an agent reads is generated from them.

```sh
python3 scripts/build.py      # regenerate manifests, universal/ and dist/
python3 scripts/validate.py   # check manifests, skills, links and generated files
python3 -B scripts/test_scripts.py
python3 -B skills/furqan-review/scripts/test_check.py
node scripts/render_pdf.js    # only after a change in posters/, before the build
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

To release a new version, change `version` in `plugin.json`, add its entry to the [changelog](CHANGELOG.md), run the build and merge. Then run the **release** workflow from the Actions tab, or push a tag such as `v1.1.0`. It repeats every check and publishes the ZIPs with their checksums.

## Licence

[MIT](LICENSE), © 2027 Zubair Shaikh, who publishes as [CodeWithJuber](https://github.com/CodeWithJuber). The posters and PDF embed Fraunces, Inter and JetBrains Mono, which stay under the [SIL Open Font License](posters/fonts/OFL.txt). Qur’an translations, tafsir and hadith are linked, not copied, and belong to their publishers.
