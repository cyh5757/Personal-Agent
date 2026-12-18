"""Selected MIT-licensed helpers from Anthropic's Knowledge Wiki quickstart.

Upstream utilities.py blob 70005c6ab633944108bfdabb69024b4e9789accc.
The original checks run on a local, read-only snapshot after every build.
"""
from pathlib import Path
import re

STUB = re.compile(r"\s*MOVED TO \[\[([^\]]+)\]\]\s*\Z")

def fill(template, **values):
    """A prompt template with each {name} placeholder replaced by its value. Only the named placeholders are
    touched, so the JSON braces elsewhere in the templates survive, which str.format would not allow."""
    for name, value in values.items():
        template = template.replace("{" + name + "}", str(value))
    return template



WIKILINK = re.compile(r"\[\[([^\[\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")  # linear: "[" excluded from the target
SLUG_RULE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ROOT_FILES = {"_index", "_schema", "SKILL", "escalations", "escalations-lower-priority"}
LEGAL_SUFFIXES = {"inc", "inc.", "llc", "l.l.c.", "lp", "l.p.", "ltd", "ltd.", "n.a.", "corp", "corp.", "co."}


def frontmatter_of(text):
    """The key: value lines of a file's leading frontmatter block as a dict of raw strings (no YAML parser:
    the files are written by agents and read by agents, and the checks below only need name and aliases)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    fields = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" in line and not line.startswith((" ", "\t")):
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip()
    return fields


def alias_list(raw):
    """Split a frontmatter aliases value written as an inline list, the way an agent reading it would:
    [a, "b, Inc.", c] -> ["a", "b, Inc.", "c"]. Quoted items keep their commas; unquoted ones split on them."""
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]"):
        raw = raw[1:-1]
    items, current, quote = [], "", ""
    for ch in raw:
        if quote:
            if ch == quote:
                quote = ""
            else:
                current += ch
        elif ch in "\"'":
            quote = ch
        elif ch == ",":
            items.append(current.strip())
            current = ""
        else:
            current += ch
    items.append(current.strip())
    return [i for i in items if i]


def wiki_lint(files, large_bytes=20_000):
    """Checks on the wiki as a set of files: files maps each store-relative path ("entities/permira.md") to its
    text. Returns a dict of findings, each a list, empty when the check passes:
      dangling_links   (path, target) for every [[link]] whose target is no file's stem; expected in
                       open_questions/ (a redlink marks a gap); elsewhere read them: the target may be a document
                       the corpus lacks, or a node the organizer should have written
      path_links       (path, target) for links written as paths or with .md; they resolve, but the schema
                       asks for bare slugs
      bad_slugs        paths whose stem breaks the slug rule (lowercase letters, digits, single hyphens)
      name_mismatch    (path, name) where the frontmatter name is not the file's stem
      split_aliases    (path, alias) for an alias that is only a legal suffix: an unquoted comma split a name
      shared_aliases   (alias, [paths]) for an alias claimed by more than one entity node
      stubs            paths whose whole content is a MOVED TO line
      not_indexed      paths that _index.md neither links ([[stem]]) nor names by path
      indexed_missing  index entries whose target is no file
      oversized        (path, bytes) for files over large_bytes, largest first (information, not an error)
    """
    stems = {}
    for path in files:
        stems.setdefault(Path(path).stem, []).append(path)
    findings = {k: [] for k in (
        "dangling_links", "path_links", "bad_slugs", "name_mismatch", "split_aliases", "shared_aliases",
        "stubs", "not_indexed", "indexed_missing", "oversized")}
    claimed = {}
    code_span = re.compile(r"`[^`\n]*`")  # links quoted as examples in backticks are not edges
    index_text = files.get("_index.md", "")
    index_targets = {Path(t.strip()).stem for t in WIKILINK.findall(index_text)}
    # per-document files share the document node's slug, so the index may name them by path instead of a link
    # named by path counts with or without the .md suffix, as a whole word (part1 must not match part10)
    index_paths = {
        p for p in files
        if re.search(r"(?<![\w/-])" + re.escape(p.removesuffix(".md")) + r"(?:\.md)?(?![\w-])", index_text)
    }
    for path, text in files.items():
        stem = Path(path).stem
        if path == "_schema.md":  # seeded by the notebook, never edited; its links are examples
            continue
        if STUB.match(text or ""):
            findings["stubs"].append(path)
            continue
        if stem not in ROOT_FILES and not SLUG_RULE.match(stem):
            findings["bad_slugs"].append(path)
        fm = frontmatter_of(text)
        if stem != "SKILL" and fm.get("name") and fm["name"].strip("\"'") != stem:
            findings["name_mismatch"].append((path, fm["name"]))
        if path.startswith("entities/"):
            for alias in alias_list(fm.get("aliases", "")):
                if alias.lower() in LEGAL_SUFFIXES:
                    findings["split_aliases"].append((path, alias))
                else:
                    claimed.setdefault(alias.lower(), []).append(path)
        for target in WIKILINK.findall(code_span.sub("", text)):
            target = target.strip()
            target_stem = Path(target).stem if ("/" in target or target.endswith(".md")) else target
            if target_stem not in stems:
                findings["dangling_links"].append((path, target))
            elif target_stem != target:
                findings["path_links"].append((path, target))
        if stem not in ROOT_FILES and stem not in index_targets and path not in index_paths:
            findings["not_indexed"].append(path)
        size = len((text or "").encode())
        if size > large_bytes:
            findings["oversized"].append((path, size))
    findings["shared_aliases"] = [(a, sorted(p)) for a, p in claimed.items() if len(set(p)) > 1]
    findings["indexed_missing"] = sorted(index_targets - set(stems) - {""})
    findings["oversized"].sort(key=lambda item: -item[1])
    return findings
