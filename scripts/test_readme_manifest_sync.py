#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "mcp-servers.json"
README_PATH = ROOT / "README.md"

MANIFEST_SOURCE = re.compile(
    r"(?P<package>[A-Za-z0-9_.-]+)(?:\[[^\]]+\])?"
    r" @ git\+https://github.com/(?P<owner>[^/]+)/(?P<repo>[^@]+)@(?P<pin>\S+)"
)
README_ROW = re.compile(
    r"^\| `(?P<server>[^`]+)` "
    r"\| \[(?P<repo_label>[^\]]+)\]\(https://github.com/(?P<repo_url>[^)]+)\) "
    r"\| `(?P<pin>[^`]+)` "
    r"\| (?P<description>.+) \|$"
)


@dataclass(frozen=True)
class ServerEntry:
    server: str
    repo: str
    pin: str


def manifest_entries(text: str) -> dict[str, ServerEntry]:
    manifest = json.loads(text)
    servers = manifest.get("mcpServers")
    assert isinstance(servers, dict), "mcp-servers.json must contain mcpServers object"

    entries: dict[str, ServerEntry] = {}
    for server, config in servers.items():
        args = config.get("args")
        assert isinstance(args, list), f"{server} args must be a list"
        source = next(
            (
                arg
                for arg in args
                if isinstance(arg, str) and "git+https://github.com/" in arg
            ),
            None,
        )
        assert source is not None, f"{server} must pin a git+https GitHub source"

        match = MANIFEST_SOURCE.fullmatch(source)
        assert match is not None, f"{server} source is not parseable: {source}"
        repo = f"{match.group('owner')}/{match.group('repo')}"
        entries[server] = ServerEntry(server=server, repo=repo, pin=match.group("pin"))

    return entries


def readme_entries(text: str) -> dict[str, ServerEntry]:
    section_match = re.search(
        r"## Servers in the marketplace\n(?P<section>.*?)(?:\n## |\Z)",
        text,
        flags=re.DOTALL,
    )
    assert (
        section_match is not None
    ), "README must contain Servers in the marketplace section"
    section = section_match.group("section")

    entries: dict[str, ServerEntry] = {}
    for line in section.splitlines():
        match = README_ROW.match(line)
        if match is None:
            continue
        repo_label = match.group("repo_label")
        repo_url = match.group("repo_url")
        assert (
            repo_label == repo_url
        ), f"{match.group('server')} repo label and URL disagree"
        server = match.group("server")
        entries[server] = ServerEntry(
            server=server,
            repo=repo_url,
            pin=match.group("pin"),
        )

    assert entries, "README server table must contain parseable server rows"
    return entries


def assert_inventory_sync(manifest_text: str, readme_text: str) -> None:
    manifest = manifest_entries(manifest_text)
    readme = readme_entries(readme_text)

    assert readme == manifest, (
        "README server table must match mcp-servers.json names, repositories, and pins\n"
        f"manifest={manifest}\nreadme={readme}"
    )

    unique_repos = {entry.repo for entry in manifest.values()}
    expected_count_sentence = (
        f"{len(manifest)} named configurations backed by {len(unique_repos)} "
        "independently versioned repositories"
    )
    normalized_readme = " ".join(readme_text.split())
    assert (
        expected_count_sentence in normalized_readme
    ), "README must distinguish named server configurations from unique repositories"


def test_synthetic_readme_manifest_mismatches_fail() -> None:
    manifest_text = MANIFEST_PATH.read_text()
    readme_text = README_PATH.read_text()

    try:
        assert_inventory_sync(
            manifest_text,
            readme_text.replace("| `dns` |", "| `dns-renamed` |", 1),
        )
    except AssertionError:
        pass
    else:
        raise AssertionError("README server-name drift must fail")

    try:
        assert_inventory_sync(
            manifest_text,
            readme_text.replace("selamy-labs/dns-mcp", "selamy-labs/wrong-dns-mcp", 1),
        )
    except AssertionError:
        pass
    else:
        raise AssertionError("README repository drift must fail")

    try:
        assert_inventory_sync(
            manifest_text,
            readme_text.replace(
                "`v0.1.0` | DNS provider", "`v9.9.9` | DNS provider", 1
            ),
        )
    except AssertionError:
        pass
    else:
        raise AssertionError("README pin drift must fail")


def main() -> int:
    assert_inventory_sync(MANIFEST_PATH.read_text(), README_PATH.read_text())
    test_synthetic_readme_manifest_mismatches_fail()
    print("README server inventory matches mcp-servers.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
