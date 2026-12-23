"""Offline static HTML quality checks; not a substitute for accessibility testing."""
import argparse
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

HTML_SUFFIXES = {".html", ".htm"}
IGNORED_DIRS = {".git", ".venv", "venv", "node_modules", "dist", "build", "__pycache__"}
LINK_ATTRS = {"a": "href", "area": "href", "link": "href", "script": "src", "img": "src", "iframe": "src", "source": "src", "video": "src", "audio": "src"}
UNLABELED_TYPES = {"hidden", "submit", "reset", "button", "image"}


class QualityParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = None
        self.title_chars = []
        self.in_title = False
        self.labels = []
        self.label_depth = 0
        self.fields = []
        self.images = []
        self.links = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        line = self.getpos()[0]
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "html":
            self.lang = attrs.get("lang", "")
        if tag == "title":
            self.in_title = True
        elif tag == "label":
            self.label_depth += 1
            if attrs.get("for"):
                self.labels.append(attrs["for"])
        elif tag == "img":
            # Empty alt is valid for intentionally decorative images.
            if attrs.get("alt") is None:
                self.images.append(line)
        elif tag in {"input", "textarea", "select"} and not (tag == "input" and (attrs.get("type") or "text").lower() in UNLABELED_TYPES):
            self.fields.append((line, attrs, self.label_depth > 0))
        if tag in LINK_ATTRS and attrs.get(LINK_ATTRS[tag]):
            self.links.append((line, attrs[LINK_ATTRS[tag]]))

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        elif tag == "label":
            self.label_depth = max(0, self.label_depth - 1)

    def handle_data(self, data):
        if self.in_title:
            self.title_chars.append(data)


def issue(file, code, line, detail):
    return {"file": file, "code": code, "line": line, "detail": detail}


def local_target(root, page, url):
    """Return (target, error), ignoring external/fragment-only references."""
    try:
        parts = urlsplit(url.strip())
    except ValueError:
        return None, "malformed URL"
    if parts.scheme or parts.netloc or not parts.path:
        return None, None
    path = unquote(parts.path)
    if path.startswith("/"):
        candidate = root / path.lstrip("/")
    else:
        candidate = page.parent / path
    try:
        candidate = candidate.resolve()
        candidate.relative_to(root)
    except (ValueError, OSError, RuntimeError):
        return None, "local link leaves checked root"
    if candidate.is_dir():
        candidate = candidate / "index.html"
    if not candidate.is_file():
        return None, "local target not found"
    return candidate, None


def check_file(path, root):
    name = path.relative_to(root).as_posix()
    p = QualityParser()
    findings = []
    try:
        p.feed(path.read_text(encoding="utf-8-sig"))
        p.close()
    except (UnicodeError, OSError, ValueError):
        return [issue(name, "READ_ERROR", 0, "Expected readable UTF-8 HTML")]
    if not p.lang or not p.lang.strip():
        findings.append(issue(name, "MISSING_LANG", 1, "Set a meaningful html lang attribute"))
    if not "".join(p.title_chars).strip():
        findings.append(issue(name, "MISSING_TITLE", 1, "Add a descriptive document title"))
    for line in p.images:
        findings.append(issue(name, "MISSING_ALT", line, "Provide alt text or an empty alt for a decorative image"))
    label_ids = set(p.labels)
    for line, attrs, wrapped in p.fields:
        labelled_by = (attrs.get("aria-labelledby") or "").split()
        has_label = (
            wrapped
            or (bool(attrs.get("id")) and attrs["id"] in label_ids)
            or bool((attrs.get("aria-label") or "").strip())
            or (bool(labelled_by) and all(i in p.ids for i in labelled_by))
        )
        if not has_label:
            findings.append(issue(name, "MISSING_LABEL", line, "Add a visible label or an appropriate accessible name"))
    for line, link in p.links:
        _, error = local_target(root, path, link)
        if error:
            findings.append(issue(name, "BROKEN_LOCAL_LINK", line, f"{error}: {link}"))
    return findings


def check_tree(root):
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError("Expected directory containing HTML")
    pages = []
    findings = []
    for path in sorted(root.rglob("*")):
        if any(part in IGNORED_DIRS for part in path.relative_to(root).parts):
            continue
        if path.is_symlink() or not path.is_file() or path.suffix.lower() not in HTML_SUFFIXES:
            continue
        try:
            path.resolve().relative_to(root)
        except ValueError:
            continue
        pages.append(path.relative_to(root).as_posix())
        findings.extend(check_file(path, root))
    return {"pages_checked": len(pages), "pages": pages, "issues": findings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Folder to check")
    parser.add_argument("--allow-findings", action="store_true", help="Keep exit code zero for demonstration reports")
    args = parser.parse_args()
    try:
        report = check_tree(args.root)
    except ValueError as e:
        parser.error(str(e))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if args.allow_findings or not report["issues"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
