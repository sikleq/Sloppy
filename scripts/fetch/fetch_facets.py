"""fetch_facets.py — Extract facet metadata for a given patch from
Valve's live patchnotes datafeed and emit a Python dict snippet ready
to paste into patch/badges.py's FACETS table.

Usage:
    python scripts/fetch/fetch_facets.py 7.40c
    python scripts/fetch/fetch_facets.py 7.39b 7.39c 7.39d
"""
import json
import sys
from urllib.request import urlopen

ENDPOINT = "https://www.dota2.com/datafeed/patchnotes?version={}&language=english"


def collect(feeds):
    """feeds: [(version, datafeed dict)] oldest first -> {facet slug: (title, colour, first version)}; a facet keeps
    the first patch it appears in, its colour defaults to Gray0."""
    seen = {}
    for version, data in feeds:
        for hero in data.get("heroes", []):
            for sub in hero.get("subsections", []):
                if sub.get("style") != "hero_facet":
                    continue
                slug = sub.get("facet")
                if not slug or slug in seen:
                    continue
                seen[slug] = (sub.get("title"), sub.get("facet_color", "Gray0"), version)
    return seen


def snippet(seen):
    lines = ["FACETS = {"]
    lines += [f'    "{slug}": ("{title}", "{color}"),  # {ver}' for slug, (title, color, ver) in sorted(seen.items())]
    return "\n".join(lines + ["}"])


def main(versions):
    if not versions:
        print("Usage: python scripts/fetch/fetch_facets.py <version> [<version> ...]")
        return 1
    feeds = []
    for version in versions:
        print(f"\n# Fetching {version}...")
        try:
            with urlopen(ENDPOINT.format(version), timeout=15) as r:
                feeds.append((version, json.loads(r.read().decode("utf-8"))))
        except Exception as e:
            print(f"  X {e}")
    seen = collect(feeds)
    print(f"\n# Found {len(seen)} unique facets across {len(versions)} patch(es).\n")
    print(snippet(seen))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
