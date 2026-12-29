"""Offline multilingual editorial validation. No external dependencies."""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit

LANGUAGES = ("cs", "sk", "en", "uk")
ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,127}$")

def normalized(value):
    return " ".join(re.sub(r"[^\w\s]", " ", unicodedata.normalize("NFKC", value).casefold()).split())

def check_url(value):
    if not isinstance(value, str) or any(c.isspace() for c in value):
        return False
    try:
        p = urlsplit(value)
        return p.scheme == "https" and bool(p.hostname) and p.username is None and p.password is None and p.port in (None, 443)
    except ValueError:
        return False

def validate(data):
    issues = []
    def add(index, field, reason):
        issues.append({"item": index, "field": field, "reason": reason})
    if not isinstance(data, list):
        add(None, "root", "expected_array")
        return {"items": 0, "valid": False, "issues": issues}
    ids = set()
    seen = {lang: {"title": set(), "body": set()} for lang in LANGUAGES}
    for i, record in enumerate(data):
        if not isinstance(record, dict):
            add(i, "record", "expected_object")
            continue
        key = record.get("id")
        if not isinstance(key, str) or not ID.fullmatch(key):
            add(i, "id", "invalid_id")
        elif key in ids:
            add(i, "id", "duplicate_id")
        else:
            ids.add(key)
        localizations = record.get("translations")
        if not isinstance(localizations, dict):
            add(i, "translations", "expected_object")
            localizations = {}
        for lang in LANGUAGES:
            loc = localizations.get(lang)
            if not isinstance(loc, dict):
                add(i, lang, "missing_translation")
                continue
            for field in ("title", "body"):
                value = loc.get(field)
                path = f"{lang}.{field}"
                if not isinstance(value, str) or not normalized(value):
                    add(i, path, "missing_text")
                    continue
                norm = normalized(value)
                if norm in seen[lang][field]:
                    add(i, path, "exact_normalized_duplicate")
                seen[lang][field].add(norm)
                if len(value) > (200 if field == "title" else 20000):
                    add(i, path, "length_limit")
        links = record.get("links", [])
        if not isinstance(links, list):
            add(i, "links", "expected_array")
        else:
            for j, link in enumerate(links):
                if not check_url(link):
                    add(i, f"links[{j}]", "invalid_https_url")
    return {"items": len(data), "valid": not issues, "issues": issues}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Local UTF-8 JSON file; never uploads it")
    args = parser.parse_args(argv)
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError) as exc:
        print(json.dumps({"valid": False, "error": type(exc).__name__}))
        return 2
    report = validate(data)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["valid"] else 1

if __name__ == "__main__":
    sys.exit(main())
