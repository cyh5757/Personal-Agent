"""Look up the best verifiable public text, retaining edition and source provenance."""
from . import wiki_sources
from .research_protocol import require
from .wiki_sources import _descriptor, _fold


def _matches_arxiv(node, doc):
    front = _fold(doc["paragraphs"][0][:2500].replace("/sync", " "))
    title = _fold(node["title"])
    # A documented title change on the same arXiv ID in the journal cross-index.
    if doc["id"] == "arxiv-2012.12556" and title == "asurveyonvisiontransformer":
        title = "asurveyonvisualtransformer"
    authors = node.get("authors") or []
    require(title and title in front, "arXiv title and indexed title differ")
    if authors:
        require(_fold(authors[0].split()[-1]) in front, "First author missing from arXiv title page")


def verify_work(node, doc):
    """Check a selected publication against its own indexed work, never just its title."""
    if doc["id"].startswith("public-"):
        from .wiki_editions import verify_public
        return verify_public(node, doc)
    desc = _descriptor(node)
    require(desc and doc["doi"].casefold() == desc["doi"].casefold() and (
        desc["id"] == doc["id"] or desc["kind"] == "open-kj" and doc["id"].startswith("open-kj-")),
        "Original does not identify the selected work")
    if desc["kind"] == "arxiv":
        _matches_arxiv(node, doc)
    elif desc["kind"] == "acl":
        require(desc["title"] == doc["title"] and desc["author"] == doc["author"],
                "Anthology title or author changed")
    return True


def acquire(node, *, online):
    """Try the catalogue edition first. Explicit online approval is never inferred."""
    from .wiki_editions import resolve_public, _path
    desc = _descriptor(node)
    # An already bound alternate edition must not silently change when the
    # preferred repository becomes available again.
    if desc and _path("public-"+node["id"]).exists():
        return resolve_public(node, online=False)
    if desc:
        try:
            doc = wiki_sources.fetch_work(node, online=online is True)
        except PermissionError:
            raise
        except (OSError, ValueError) as exc:
            # An unavailable publisher may have a named, cross-indexed copy.
            # Do not hide a corrupt receipt by switching to a different URL.
            eligible = isinstance(exc, OSError) or str(exc).startswith(
                ("Missing Anthology title", "Missing Anthology author", "Missing page text"))
            if not eligible or online is not True or desc["kind"] not in ("arxiv","acl"):
                raise
            return resolve_public(node, online=True)
        if desc["kind"] == "arxiv":
            doc = dict(doc, author=desc["author"] or doc["author"], edition="arXiv v"+str(doc["version"]))
        else:
            doc = dict(doc, edition="ACL Anthology" if desc["kind"]=="acl" else "Korea Journal")
    else:
        doc = resolve_public(node, online=online is True)
    verify_work(node, doc)
    return doc

