"""Offline lookup for a complete term or alias. Never rewrites transcripts."""
import argparse
from collections import defaultdict
from dataclasses import dataclass
import json
from pathlib import Path
import sys
import unicodedata

from validate import validate

_PERSIAN = str.maketrans({"ي": "ی", "ى": "ی", "ك": "ک", "\u200c": " "})


def normalize(value):
    """Normalize a lookup key, not the stored text or user input."""
    value = unicodedata.normalize("NFC", value).translate(_PERSIAN)
    return " ".join(value.casefold().split())


@dataclass(frozen=True)
class Term:
    id: str
    domain: str
    canonical: str
    aliases: tuple
    source: str
    review_status: str


class Lexicon:
    def __init__(self, terms):
        self._index = defaultdict(list)
        for term in terms:
            forms = dict.fromkeys(normalize(s) for s in (term.canonical, *term.aliases))
            for form in forms:
                self._index[form].append(term)

    @classmethod
    def from_directory(cls, root):
        root = Path(root)
        validate(root)
        terms = []
        for file in sorted(root.rglob("*.jsonl")):
            with file.open(encoding="utf-8") as stream:
                for line in stream:
                    if line.strip():
                        row = json.loads(line)
                        terms.append(Term(row["id"], row["domain"], row["canonical"],
                                          tuple(row["aliases"]), row["source"],
                                          row["review_status"]))
        return cls(terms)

    def lookup(self, query, *, domain=None, include_pending=False):
        key = normalize(query)
        if not key:
            raise ValueError("empty lookup term")
        matches = [term for term in self._index.get(key, ())
                   if domain is None or term.domain == domain]
        visible = [term for term in matches if term.review_status == "approved"
                   or include_pending]
        canonical_choices = {(term.domain, normalize(term.canonical)) for term in visible}
        withheld = len(matches) - len(visible)
        if not visible:
            status = "review_required" if withheld else "not_found"
        elif len(canonical_choices) > 1:
            status = "ambiguous"
        elif withheld or any(term.review_status != "approved" for term in visible):
            status = "review_required"
        else:
            status = "matched"
        candidates = []
        for term in sorted(visible, key=lambda t: (t.domain, normalize(t.canonical), t.id)):
            is_canonical = normalize(term.canonical) == key
            evidence = term.canonical if is_canonical else next(
                a for a in term.aliases if normalize(a) == key)
            candidates.append({
                "id": term.id, "domain": term.domain, "canonical": term.canonical,
                "source": term.source, "review_status": term.review_status,
                "matched_form": evidence, "match_kind": "canonical" if is_canonical else "alias",
            })
        return {"schema_version": 1, "query": query, "domain": domain,
                "status": status, "withheld_pending": withheld, "candidates": candidates}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("term", help="one complete term or alias, not a transcript")
    parser.add_argument("--domain", help="exact domain ID; no cross-domain fallback")
    parser.add_argument("--include-pending", action="store_true",
                        help="show unreviewed candidates for evaluation only")
    parser.add_argument("--data", type=Path, default=Path(__file__).resolve().parent / "data")
    args = parser.parse_args(argv)
    try:
        result = Lexicon.from_directory(args.data).lookup(
            args.term, domain=args.domain, include_pending=args.include_pending)
    except (OSError, ValueError, AttributeError, TypeError) as exc:
        parser.exit(2, f"lookup: {ascii(str(exc))}\n")
    # ASCII-escaped JSON transports Persian safely through Windows pipes.
    print(json.dumps(result, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
