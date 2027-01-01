#!/usr/bin/env python3
"""Check that the plugin stays loadable by every agent it targets.

    python3 scripts/validate.py

Covers what no single agent's own validator sees: the portable manifest rules,
the skills, links between files, copies that must stay identical and derived
files that must match their source. Standard library only.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402

ROOT = build.ROOT
SKILLS = build.SKILLS
SCHEMA = "https://agent-plugins.org/schemas/%s/plugin.schema.json"
# Top-level fields the closed Agent Plugins manifest schema permits, per version.
FIELDS = {"1.0.0": {"$schema", "name", "version", "description", "author", "homepage",
                    "repository", "license", "keywords", "extensions"}}
FIELDS["1.1.0"] = FIELDS["1.0.0"] | {"displayName", "privacyPolicyUrl", "termsOfServiceUrl"}
PLUGIN_NAME = re.compile(r"[a-z0-9]([a-z0-9.-]{0,62}[a-z0-9])?$")
SKILL_NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*$")
LINK = re.compile(r"\[[^\]]+\]\(([^)\s]+)\)")
# Hand-written Markdown whose relative links must resolve. The source guide
# names files of the original pack and is not checked.
DOCS = ["README.md", "AGENTS.md", "CHANGELOG.md"]
OPENAI_YAML = re.compile(r'interface:\n  display_name: "([^"]+)"\n  short_description: "([^"]+)"\n'
                         r'  default_prompt: "([^"]+)"\n')
# Wording corrected in 1.1.0 that must not come back. The guide's own list of corrections is exempt.
RETIRED = ("tastughna", "legislative wahy", "legislative prophet", "tabyyanu", "witnessed yaqin with", "(verbatim)", "107 fidya",
           "--no-sandbox", "npm i -g")

errors = []


def check(condition, message):
    if not condition:
        errors.append(message)


def unique(pairs):
    obj = {}
    for key, value in pairs:
        check(key not in obj, "duplicate JSON key %r" % key)
        obj[key] = value
    return obj


def load(rel):
    try:
        data = json.loads((ROOT / rel).read_text(encoding="utf8"), object_pairs_hook=unique)
    except (OSError, ValueError, RecursionError) as err:
        check(False, "%s: %s" % (rel, err))
        return {}
    check(isinstance(data, dict), "%s: the top level must be an object" % rel)
    return data if isinstance(data, dict) else {}


def typed(obj, key, kind, where):
    """Return obj[key] if it has the right type, otherwise record an error and return an empty one."""
    value = obj.get(key, kind())
    check(isinstance(value, kind), "%s: %s must be %s" % (where, key, kind.__name__))
    return value if isinstance(value, kind) else kind()


def portable_manifest():
    m = load("plugin.json")
    version = next((v for v in FIELDS if m.get("$schema") == SCHEMA % v), None)
    check(version, "plugin.json: $schema is not a known Agent Plugins version")
    unknown = set(m) - FIELDS.get(version, set(m))
    check(not unknown, "plugin.json: fields outside the closed schema: %s" % sorted(unknown))
    name = typed(m, "name", str, "plugin.json")
    check(PLUGIN_NAME.match(name) and ".." not in name and "--" not in name,
          "plugin.json: name breaks the Agent Plugins naming rules")
    check(re.match(r"\d+\.\d+\.\d+$", typed(m, "version", str, "plugin.json")),
          "plugin.json: version must look like 1.2.3")
    check(typed(m, "description", str, "plugin.json").strip(), "plugin.json: description is empty")
    check(set(typed(m, "author", dict, "plugin.json")) <= {"name", "email", "url"},
          "plugin.json: unknown author field")
    extensions = typed(m, "extensions", dict, "plugin.json")
    check(all(isinstance(v, dict) for v in extensions.values()),
          "plugin.json: every extensions value must be an object")
    interface = typed(typed(extensions, "com.openai", dict, "plugin.json"), "interface", dict,
                      "plugin.json: com.openai")
    for key in ("logo", "composerIcon"):
        icon = typed(interface, key, str, "plugin.json: com.openai")
        check(icon.startswith("./") and (ROOT / icon).is_file(),
              "plugin.json: com.openai %s does not point at a file" % key)
    # Agent Plugins 1.1.0 reserves the root assets/ directory for the plugin icon.
    extra = [p.name for p in (ROOT / "assets").iterdir() if not re.match(r"icon\.[a-z0-9]+$", p.name)]
    check(not extra, "assets/: only icon.* may live here, found %s" % extra)
    check((ROOT / "assets" / "icon.png").is_file(), "assets/icon.png is missing")
    for rel in ("mcp.json", "hooks.json"):
        check(not (ROOT / rel).exists() or str(load(rel).get("$schema")).split("/")[-2:-1] == [version],
              "%s must target the same Agent Plugins version as plugin.json" % rel)


def licence():
    m = load("plugin.json")
    path = ROOT / "LICENSE"
    check(path.is_file() and path.read_text(encoding="utf8").strip(), "LICENSE is missing or empty")
    check(typed(m, "license", str, "plugin.json").strip(), "plugin.json: license is missing")


def openai_listing(folder, title):
    path = folder / "agents" / "openai.yaml"
    rel = path.relative_to(ROOT).as_posix()
    match = OPENAI_YAML.fullmatch(path.read_text(encoding="utf8")) if path.is_file() else None
    check(match, "%s: expected display_name, short_description and default_prompt in quotes" % rel)
    if match:
        check(match.group(1) == title, "%s: display_name must equal the skill title %r" % (rel, title))
        check(25 <= len(match.group(2)) <= 64, "%s: short_description must be 25 to 64 characters" % rel)


def skills():
    dirs = build.skill_dirs()
    check(dirs, "skills/: no skills found")
    names = []
    for d in dirs:
        rel = d.relative_to(ROOT).as_posix()
        try:
            meta, body = build.split_skill(d / "SKILL.md")
        except ValueError as err:
            check(False, str(err))
            continue
        name, desc = meta.get("name", ""), meta.get("description", "")
        names.append(name)
        check(name == d.name, "%s: frontmatter name must equal the directory name" % rel)
        check(SKILL_NAME.match(name) and len(name) <= 64, "%s: invalid skill name" % rel)
        check(0 < len(desc) <= 1024, "%s: description must be 1 to 1024 characters" % rel)
        check(desc.startswith("Use when "), "%s: description must start with the trigger, 'Use when'" % rel)
        check(" Not for " in desc, "%s: description must say what the skill is not for" % rel)
        check(build.STANDARD_HEADING in body, "%s: shared standard section is missing" % rel)
        openai_listing(d, body.splitlines()[0].lstrip("# "))
    check(len(names) == len(set(names)), "skills/: duplicate skill names")
    nested = [p for p in SKILLS.rglob("SKILL.md") if p.parent.parent != SKILLS]
    check(not nested, "skills/: SKILL.md below the first level is never discovered: %s" % nested)
    # Each skill carries its own copy of shared notes so it works when installed alone.
    by_name = {}
    for path in SKILLS.glob("*/references/*.md"):
        by_name.setdefault(path.name, []).append(path)
    for name, copies in by_name.items():
        check(len({p.read_bytes() for p in copies}) == 1,
              "copies of references/%s differ between skills" % name)


def links():
    docs = [ROOT / d for d in DOCS if (ROOT / d).is_file()]
    docs += [p for p in SKILLS.rglob("*.md") if p.name != "guide.md"]
    for doc in docs:
        for target in LINK.findall(doc.read_text(encoding="utf8")):
            if re.match(r"[a-z]+:|#", target):
                continue
            path = (doc.parent / target.split("#")[0]).resolve()
            inside = ROOT in path.parents or path == ROOT
            check(inside and path.exists(),
                  "%s: broken link %s" % (doc.relative_to(ROOT).as_posix(), target))


def wording():
    """Corrected mistakes stay corrected, in the sources and in what is built from them."""
    files = [p for p in SKILLS.rglob("*") if p.suffix in (".md", ".mmd")]
    files += (ROOT / "posters").glob("*.svg")
    for path in files:
        text = path.read_text(encoding="utf8")
        for phrase in RETIRED:
            check(phrase not in text, "%s: retired wording %r" % (path.relative_to(ROOT).as_posix(), phrase))


def readme():
    """Install commands name the repository many times, so a rename must reach all of them."""
    path = ROOT / "README.md"
    if not path.is_file():
        check(False, "README.md is missing")
        return
    slug = typed(load("plugin.json"), "repository", str, "plugin.json").split("github.com/")[-1]
    named = set(re.findall(r"CodeWithJuber/[\w.-]*\w", path.read_text(encoding="utf8")))
    check(named == {slug}, "README.md: repository names %s, plugin.json says %s" % (sorted(named), slug))
    version = load("plugin.json").get("version")
    log = ROOT / "CHANGELOG.md"
    check(log.is_file() and "\n## %s" % version in log.read_text(encoding="utf8"),
          "CHANGELOG.md has no entry for version %s" % version)


def derived():
    try:
        expected = build.generated()
    except (AttributeError, KeyError, OSError, TypeError, ValueError) as err:
        check(False, "build failed: %s: %s" % (type(err).__name__, err))
        return
    for rel, content in expected.items():
        path = ROOT / rel
        check(path.is_file() and path.read_text(encoding="utf8") == content,
              "%s is stale, run python3 scripts/build.py" % rel)
    check(build.posters.pdf_is_current(),
          "posters.pdf is older than posters/, run node scripts/render_pdf.js")
    # Every manifest an agent reads must name the same plugin and version.
    m = load("plugin.json")
    for rel in (".codex-plugin/plugin.json", ".claude-plugin/plugin.json",
                "gemini-extension.json", ".antigravity-plugin/plugin.json",
                ".kimi-plugin/plugin.json"):
        other = load(rel)
        check((other.get("name"), other.get("version")) == (m.get("name"), m.get("version")),
              "%s: name or version differs from plugin.json" % rel)
    # A context file is loaded into every session, which the skills make unnecessary.
    check(not list(ROOT.glob("GEMINI.md")) and "contextFileName" not in load("gemini-extension.json"),
          "Gemini context file found: keep guidance in the skills, which load on demand")


def main():
    for step in (portable_manifest, licence, skills, links, wording, readme, derived):
        step()
    if errors:
        print("\n".join("FAIL " + e for e in errors), file=sys.stderr)
        return 1
    print("OK: manifests, %d skills, links and derived files are consistent."
          % len(build.skill_dirs()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
