#!/usr/bin/env python3
"""Regenerate everything derived from plugin.json, skills/ and posters/.

    python3 scripts/build.py          write manifests, universal/, poster pages and dist/
    python3 scripts/build.py --check  fail if a committed derived file is stale

Root plugin.json (Agent Plugins format), skills/ and posters/ are the only sources.
Standard library only.
"""
import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posters  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
# Marketplace names are global per agent, so the name follows the plugin, not the owner.
MARKETPLACE = "quranic-creativity"
STANDARD_HEADING = "## Standard for all four posters"
INSTRUCTIONS_LIMIT = 8000  # custom GPT instruction field

# Reference notes small enough to inline into the single-file knowledge bundle.
APPENDICES = [
    ("apply-workflow/references/map.md", "Find the relevant panel"),
    ("apply-workflow/references/codes.md", "What the codes mean"),
    ("apply-workflow/references/anchors.md", "Reading the cited passages"),
    ("apply-workflow/references/loops.md", "Loop cards"),
    ("furqan-review/references/routes.md", "Review decisions"),
    ("creative-workshop/references/workshop.md", "Workshop examples"),
]
# Files copied into the installable plugin zip.
PLUGIN_FILES = ["plugin.json", "README.md", "LICENSE", "CHANGELOG.md", "gemini-extension.json"]
PLUGIN_DIRS = [".antigravity-plugin", ".claude-plugin", ".codex-plugin", ".kimi-plugin", "assets",
               "skills"]


def dumps(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


def manifest():
    return json.loads((ROOT / "plugin.json").read_text(encoding="utf8"))


def skill_dirs():
    return sorted(p for p in SKILLS.iterdir() if (p / "SKILL.md").is_file())


def split_skill(path):
    """Return (frontmatter dict, body) for a SKILL.md with simple key: value frontmatter."""
    text = path.read_text(encoding="utf8")
    match = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not match:
        raise ValueError("%s: missing frontmatter" % path)
    meta = {}
    for line in match.group(1).splitlines():
        key, _, value = line.partition(":")
        value = value.strip()
        if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        meta[key.strip()] = value
    return meta, match.group(2).strip() + "\n"


def slug(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def derived_manifests():
    m = manifest()
    interface = m["extensions"]["com.openai"]["interface"]
    name, version, desc = m["name"], m["version"], m["description"]
    author = m.get("author", {})
    common = {k: m[k] for k in ("homepage", "repository", "license") if k in m}
    keywords = m.get("keywords", [])

    codex = {"name": name, "version": version, "description": desc, "author": author,
             **common, "keywords": keywords, "skills": "./skills", "interface": interface}
    claude = {"name": name, "displayName": interface["displayName"], "version": version,
              "description": desc, "author": author, **common, "keywords": keywords}
    marketplace = {
        "name": MARKETPLACE,
        "owner": {"name": author.get("name", name)},
        "metadata": {"description": "%s skills for AI agents" % interface["displayName"]},
        "plugins": [{"name": name, "source": "./", "description": desc, "version": version,
                     "category": interface.get("category", "Other"), "keywords": keywords}],
    }
    # No context file: skills are discovered from skills/ and load on demand.
    gemini = {"name": name, "version": version, "description": desc}
    # Antigravity's own manifest takes precedence over the root one and adds the icon,
    # display name and starter prompts that the portable 1.0.0 schema has no field for.
    antigravity = {
        "$schema": "https://antigravity.google/schemas/v1/plugin.json",
        "name": name, "displayName": interface["displayName"], "version": version,
        "description": desc, "logo": interface["logo"][2:],
        "suggestedPrompts": interface.get("defaultPrompt", [])[:3],
        "author": author, **common, "keywords": keywords,
    }
    kimi = {
        "name": name, "version": version, "description": desc, "keywords": keywords,
        "author": {k: author[k] for k in ("name", "email") if k in author},
        **{k: m[k] for k in ("homepage", "license") if k in m},
        "skills": "./skills/",
        "interface": {
            "displayName": interface["displayName"],
            "shortDescription": interface["shortDescription"],
            "longDescription": interface["longDescription"],
            "developerName": interface["developerName"],
            "websiteURL": m.get("homepage", ""),
        },
    }
    return {
        ".codex-plugin/plugin.json": dumps(codex),
        ".claude-plugin/plugin.json": dumps(claude),
        ".claude-plugin/marketplace.json": dumps(marketplace),
        "gemini-extension.json": dumps(gemini),
        ".antigravity-plugin/plugin.json": dumps(antigravity),
        ".kimi-plugin/plugin.json": dumps(kimi),
    }


def routing_table():
    """The route table in apply-workflow, which every mode list needs to agree with."""
    _, body = split_skill(SKILLS / "apply-workflow" / "SKILL.md")
    match = re.search(r"^## Route the request\n\n(.*?)(?=^## )", body, re.S | re.M)
    if not match:
        raise ValueError("apply-workflow/SKILL.md: the 'Route the request' section is missing")
    return match.group(1).strip()


def universal_files():
    """Single-file prompt bundle for chat apps that have no plugin or skill support."""
    m = manifest()
    interface = m["extensions"]["com.openai"]["interface"]
    blob = m["repository"].rstrip("/") + "/blob/main/skills/"
    skills = [(d.name, *split_skill(d / "SKILL.md")) for d in skill_dirs()]
    standards = {body[body.index(STANDARD_HEADING):] for _, _, body in skills}
    if len(standards) != 1:
        raise ValueError("the shared standard section differs between skills")
    standard = standards.pop().strip()
    # Identical copies of a note live in several skills, so match inlined notes by content.
    inlined = {(SKILLS / path).read_bytes(): "#" + slug(title) for path, title in APPENDICES}

    def relink(text, base, inline=True):
        """Point relative links at the inlined copy, or at the file in the repository."""
        def swap(match):
            label, target = match.group(1), match.group(2)
            if re.match(r"[a-z]+:|#", target):
                return match.group(0)
            path = (base / target).resolve()
            if not path.is_file():
                raise ValueError("broken link %r in %s" % (target, base))
            anchor = inline and inlined.get(path.read_bytes())
            return "[%s](%s)" % (label, anchor or blob + path.relative_to(SKILLS).as_posix())
        return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", swap, text)

    def demote(text):
        return re.sub(r"^(#+) ", lambda x: "#" + x.group(1) + " ", text, flags=re.M)

    modes = "\n".join("- **%s** — %s" % (body.splitlines()[0].lstrip("# "), meta["description"])
                      for _, meta, body in skills)
    instructions = "\n".join([
        "# %s — instructions" % interface["displayName"], "",
        interface["longDescription"], "",
        "Generated from this repository's skills by `scripts/build.py`. Do not edit by hand.", "",
        "## Choose the mode", "",
        modes, "",
        routing_table(), "",
        "If the knowledge file (`knowledge.md`) is attached, follow the matching section there "
        "for the full procedure. Without it, apply the standard below and say that the detailed "
        "stage guide is not loaded.", "",
        relink(standard, SKILLS / skills[0][0], inline=False), "",
    ])
    if len(instructions) > INSTRUCTIONS_LIMIT:
        raise ValueError("universal/instructions.md is %d characters, over %d"
                         % (len(instructions), INSTRUCTIONS_LIMIT))

    parts = [
        "# %s — knowledge" % interface["displayName"], "",
        "Generated from this repository's skills by `scripts/build.py`. Do not edit by hand. "
        "Attach this file as knowledge next to `instructions.md`. Links that leave this file "
        "point to the full guide, diagrams and checker in the repository.", "",
    ]
    for name, _, body in skills:
        body = body[:body.index(STANDARD_HEADING)].strip()
        parts += [demote(relink(body, SKILLS / name)), ""]
    parts += [relink(standard, SKILLS / skills[0][0]), ""]
    for path, title in APPENDICES:
        text = (SKILLS / path).read_text(encoding="utf8").strip()
        if not text.startswith("# " + title):
            raise ValueError("%s: expected title %r" % (path, title))
        parts += [demote(relink(text, (SKILLS / path).parent)), ""]
    return {"universal/instructions.md": instructions,
            "universal/knowledge.md": "\n".join(parts).rstrip() + "\n"}


def generated():
    return {**derived_manifests(), **universal_files(), **posters.generated()}


def write_zip(target, entries):
    """Deterministic zip: sorted entries, fixed timestamps."""
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for arcname, path in sorted(entries):
            info = zipfile.ZipInfo(arcname, date_time=(2027, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes())


def tree(base, prefix):
    return [(prefix + p.relative_to(base).as_posix(), p) for p in base.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts]


def build_dist():
    m = manifest()
    dist = ROOT / "dist"
    entries = [(f, ROOT / f) for f in PLUGIN_FILES]
    for d in PLUGIN_DIRS:
        entries += tree(ROOT / d, d + "/")
    # No version in the file name, so links to the latest release never go stale.
    plugin_zip = dist / (m["name"] + ".zip")
    write_zip(plugin_zip, entries)
    built = [plugin_zip]
    for skill in skill_dirs():
        target = dist / "skills" / (skill.name + ".zip")
        write_zip(target, tree(skill, skill.name + "/") + [(skill.name + "/LICENSE", ROOT / "LICENSE")])
        built.append(target)
    sums = dist / "SHA256SUMS"
    sums.write_text("".join("%s  %s\n" % (hashlib.sha256(p.read_bytes()).hexdigest(), p.name)
                            for p in built), encoding="utf8")
    return built + [sums]


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Regenerate everything derived from plugin.json, skills/ and posters/.")
    parser.add_argument("--check", action="store_true",
                        help="write nothing, fail if a committed derived file is stale")
    args = parser.parse_args(argv)
    # Build every file in memory first, so a failure leaves the repository untouched.
    try:
        files = generated()
        missing = [f for f in PLUGIN_FILES if f not in files and not (ROOT / f).is_file()]
        if missing:
            raise ValueError("missing: " + ", ".join(missing))
    except (AttributeError, KeyError, OSError, TypeError, ValueError) as err:
        print("Build failed, nothing was written: %s: %s" % (type(err).__name__, err),
              file=sys.stderr)
        return 1
    stale = []
    for rel, content in files.items():
        path = ROOT / rel
        if not path.is_file() or path.read_text(encoding="utf8") != content:
            stale.append(rel)
    if not posters.pdf_is_current():
        print("posters.pdf is older than posters/, run node scripts/render_pdf.js", file=sys.stderr)
        return 1
    if args.check:
        if stale:
            print("Stale, run python3 scripts/build.py: " + ", ".join(stale), file=sys.stderr)
            return 1
        print("Derived files are up to date.")
        return 0
    for rel in stale:
        path = ROOT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(files[rel], encoding="utf8")
        print("wrote " + rel)
    for path in build_dist():
        print("built " + path.relative_to(ROOT).as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main())
