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
# Hand-written Markdown whose relative links must resolve. The source guide is
# kept exactly as supplied and is not checked.
DOCS = ["README.md", "AGENTS.md"]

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
        return json.loads((ROOT / rel).read_text(encoding="utf8"), object_pairs_hook=unique)
    except (OSError, ValueError) as err:
        check(False, "%s: %s" % (rel, err))
        return {}


def portable_manifest():
    m = load("plugin.json")
    version = next((v for v in FIELDS if m.get("$schema") == SCHEMA % v), None)
    check(version, "plugin.json: $schema is not a known Agent Plugins version")
    unknown = set(m) - FIELDS.get(version, set(m))
    check(not unknown, "plugin.json: fields outside the closed schema: %s" % sorted(unknown))
    name = m.get("name", "")
    check(PLUGIN_NAME.match(name) and ".." not in name and "--" not in name,
          "plugin.json: name breaks the Agent Plugins naming rules")
    check(set(m.get("author", {})) <= {"name", "email", "url"}, "plugin.json: unknown author field")
    check(all(isinstance(v, dict) for v in m.get("extensions", {}).values()),
          "plugin.json: every extensions value must be an object")
    interface = m.get("extensions", {}).get("com.openai", {}).get("interface", {})
    for key in ("logo", "composerIcon"):
        icon = interface.get(key, "")
        check(icon.startswith("./") and (ROOT / icon).is_file(),
              "plugin.json: com.openai %s does not point at a file" % key)
    # Agent Plugins 1.1.0 reserves the root assets/ directory for the plugin icon.
    extra = [p.name for p in (ROOT / "assets").iterdir() if not re.match(r"icon\.[a-z0-9]+$", p.name)]
    check(not extra, "assets/: only icon.* may live here, found %s" % extra)
    check((ROOT / "assets" / "icon.png").is_file(), "assets/icon.png is missing")
    for rel in ("mcp.json", "hooks.json"):
        check(not (ROOT / rel).exists() or load(rel).get("$schema", "").split("/")[-2:-1] == [version],
              "%s must target the same Agent Plugins version as plugin.json" % rel)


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
        check(build.STANDARD_HEADING in body, "%s: shared standard section is missing" % rel)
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


def derived():
    try:
        expected = build.generated()
    except (KeyError, ValueError) as err:
        check(False, "build failed: %s" % err)
        return
    for rel, content in expected.items():
        path = ROOT / rel
        check(path.is_file() and path.read_text(encoding="utf8") == content,
              "%s is stale, run python3 scripts/build.py" % rel)
    check(len(expected["universal/instructions.md"]) <= build.INSTRUCTIONS_LIMIT,
          "universal/instructions.md exceeds %d characters" % build.INSTRUCTIONS_LIMIT)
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
    for step in (portable_manifest, skills, links, derived):
        step()
    if errors:
        print("\n".join("FAIL " + e for e in errors), file=sys.stderr)
        return 1
    print("OK: manifests, %d skills, links and derived files are consistent."
          % len(build.skill_dirs()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
