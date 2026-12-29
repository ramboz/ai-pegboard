#!/usr/bin/env python3
"""bump_catalog.py — pin every catalog plugin to its newest GitHub release.

For each plugin in catalog.json whose `pin` is not false:
    1. the release: with a `series` such as "v3.", the highest version among the releases
       whose tag starts with it, betas included; without one, the repo's latest release
    2. GET /repos/{repo}/git/ref/tags/{tag}          → commit SHA (annotated tags are peeled)
    3. GET /repos/{repo}/contents/{path}?ref={tag}   → every declared host package exists at that
       tag, and its plugin.json has the plugin's name and the release's version
then rewrites catalog.json's `version` / `ref` / `sha`. Run
`python3 scripts/build_marketplaces.py` afterwards to regenerate the descriptors.

Honours GH_TOKEN / GITHUB_TOKEN (unauthenticated GitHub API allows 60 requests/hour).

Usage:
    python3 scripts/bump_catalog.py [--plugin NAME ...] [--dry-run]

Exit codes: 0 updated or already current · 1 a declared host package is missing or a wrong
one at the release tag (that plugin is left untouched) · 2 GitHub API / network error
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent
API = "https://api.github.com"
_KEY_ORDER = (
    "name", "description", "repo", "homepage", "category", "keywords",
    "pin", "series", "version", "ref", "sha", "hosts",
)
MANIFESTS = {"claude": ".claude-plugin/plugin.json", "codex": ".codex-plugin/plugin.json", "copilot": ".plugin/plugin.json"}
_VERSION_RE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)(?:-([a-z]+)\.(\d+))?$")


class ApiError(RuntimeError):
    pass


def _api(path: str) -> Any:
    """GET an API path; None on 404, ApiError on anything else that fails."""
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "ai-pegboard-bump-catalog",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(f"{API}{path}", headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise ApiError(f"GET {path} → HTTP {exc.code}: {exc.reason}") from None
    except (urllib.error.URLError, TimeoutError) as exc:
        raise ApiError(f"GET {path} failed: {exc}") from None


def _order(tag: str) -> Optional[tuple]:
    """A key that sorts versions, a final one after its betas; None when `tag` isn't a version."""
    match = _VERSION_RE.match(tag)
    if match is None:
        return None
    major, minor, patch, stage, number = match.groups()
    return (int(major), int(minor), int(patch), stage is None, stage or "", int(number or 0))


def newest_tag(repo: str, series: Optional[str]) -> Optional[str]:
    if series is None:
        release = _api(f"/repos/{repo}/releases/latest")
        return release["tag_name"] if release else None
    tags: List[str] = []
    page = 1
    while True:
        releases = _api(f"/repos/{repo}/releases?per_page=100&page={page}") or []
        tags += [r["tag_name"] for r in releases if not r.get("draft")]
        if len(releases) < 100:
            break
        page += 1
    return max((t for t in tags if t.startswith(series) and _order(t)), key=_order, default=None)


def resolve_release(repo: str, series: Optional[str] = None) -> Optional[Dict[str, str]]:
    """{'tag', 'version', 'sha'} for the repo's newest release in the series, or None when it has none."""
    tag = newest_tag(repo, series)
    if tag is None:
        return None
    ref = _api(f"/repos/{repo}/git/ref/tags/{tag}")
    if ref is None:
        raise ApiError(f"{repo}: release {tag} exists but its tag ref is missing")
    obj = ref["object"]
    sha = obj["sha"]
    if obj["type"] == "tag":  # annotated tag → peel to the commit
        peeled = _api(f"/repos/{repo}/git/tags/{sha}")
        if peeled is None:
            raise ApiError(f"{repo}: cannot peel annotated tag {tag}")
        sha = peeled["object"]["sha"]
    return {"tag": tag, "version": tag[1:] if tag.startswith("v") else tag, "sha": sha}


def wrong_packages(plugin: Dict[str, Any], release: Dict[str, str]) -> List[str]:
    """What is wrong with the plugin's host packages at the release: missing, or another name or version."""
    problems = []
    for host, spec in plugin["hosts"].items():
        path = spec["path"]
        base = f"/repos/{plugin['repo']}/contents/"
        prefix = "" if path in ("", ".") else f"{path}/"
        if prefix and _api(f"{base}{path}?ref={release['tag']}") is None:
            problems.append(f"{host}: {path} is missing")
            continue
        file = _api(f"{base}{prefix}{MANIFESTS[host]}?ref={release['tag']}")
        if file is None:
            problems.append(f"{host}: {prefix}{MANIFESTS[host]} is missing")
            continue
        manifest = json.loads(base64.b64decode(file["content"]))
        found = (manifest.get("name"), manifest.get("version"))
        if found != (plugin["name"], release["version"]):
            problems.append(f"{host}: the package is {found[0]} {found[1]}")
    return problems


def _ordered(plugin: Dict[str, Any]) -> Dict[str, Any]:
    ordered = {key: plugin[key] for key in _KEY_ORDER if key in plugin}
    ordered.update({key: value for key, value in plugin.items() if key not in ordered})
    return ordered


def bump(catalog_path: Path, only: Optional[List[str]] = None, dry_run: bool = False, out=None) -> int:
    out = out or sys.stdout
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    exit_code = 0
    changed = False
    for index, plugin in enumerate(catalog["plugins"]):
        name = plugin["name"]
        if only and name not in only:
            continue
        if plugin.get("pin") is False:
            out.write(f"{name}: pin=false, tracking the default branch — skipped\n")
            continue
        series = plugin.get("series")
        release = resolve_release(plugin["repo"], series)
        if release is None:
            what = f"no release {series}* yet" if series else "no GitHub release yet"
            out.write(f"{name}: {plugin['repo']} has {what} — skipped\n")
            continue
        wrong = wrong_packages(plugin, release)
        if wrong:
            out.write(f"{name}: {release['tag']} doesn't have the declared packages ({'; '.join(wrong)}) — NOT bumped\n")
            exit_code = 1
            continue
        before = (plugin.get("version"), plugin.get("ref"), plugin.get("sha"))
        after = (release["version"], release["tag"], release["sha"])
        if before == after:
            out.write(f"{name}: already at {release['tag']}\n")
            continue
        out.write(f"{name}: {before[1] or 'unpinned'} → {release['tag']} ({release['sha'][:12]})\n")
        plugin["version"], plugin["ref"], plugin["sha"] = after
        catalog["plugins"][index] = _ordered(plugin)
        changed = True
    if changed and not dry_run:
        catalog_path.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        out.write("catalog.json updated — now run: python3 scripts/build_marketplaces.py\n")
    elif changed:
        out.write("dry run: catalog.json not written\n")
    return exit_code


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--catalog", default=str(ROOT / "catalog.json"))
    parser.add_argument("--plugin", action="append", help="only bump this plugin (repeatable)")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        return bump(Path(args.catalog), only=args.plugin, dry_run=args.dry_run)
    except ApiError as exc:
        sys.stderr.write(f"ERROR: {exc}\n")
        return 2


if __name__ == "__main__":
    sys.exit(main())
