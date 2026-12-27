#!/usr/bin/env python3
"""Sync Casks/blockintosh.rb with the latest multision/blockintosh-releases release."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

UPSTREAM_REPO = "multision/blockintosh-releases"
RELEASES_API = f"https://api.github.com/repos/{UPSTREAM_REPO}/releases?per_page=10"
TAG_RE = re.compile(r"^v?(\d+(?:\.\d+)+)-([a-zA-Z]+)\.(\d+(?:\.\d+)*)$")
SHA256_LINE_RE = re.compile(r"^([0-9a-fA-F]{64})\s+\*?(.+?)\s*$")


def github_get(url: str, accept: str = "application/vnd.github+json") -> bytes:
    headers = {
        "User-Agent": "hyrilx-homebrew-tap-updater/1.0",
        "Accept": accept,
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.read()
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub request failed ({exc.code}) for {url}: {body[:300]}") from exc


def parse_sha256sums(text: str) -> dict[str, str]:
    sums: dict[str, str] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        match = SHA256_LINE_RE.match(line)
        if match:
            digest, filename = match.group(1).lower(), Path(match.group(2)).name
            sums[filename] = digest
    return sums


def fetch_latest_release() -> dict[str, str]:
    releases = json.loads(github_get(RELEASES_API).decode("utf-8"))
    for release in releases:
        if release.get("draft"):
            continue

        tag = release.get("tag_name", "")
        match = TAG_RE.match(tag)
        if not match:
            continue

        ver, channel, build = match.group(1), match.group(2), match.group(3)
        arm_dmg = f"Blockintosh-{ver}-build{build}.dmg"
        intel_dmg = f"Blockintosh-Intel-{ver}-build{build}.dmg"

        assets = {a["name"]: a["browser_download_url"] for a in release.get("assets", [])}
        if arm_dmg not in assets or intel_dmg not in assets or "SHA256SUMS.txt" not in assets:
            continue

        sums_text = github_get(assets["SHA256SUMS.txt"], accept="application/octet-stream").decode("utf-8")
        sums = parse_sha256sums(sums_text)
        arm_sha = sums.get(arm_dmg)
        intel_sha = sums.get(intel_dmg)
        if not arm_sha or not intel_sha:
            raise RuntimeError(
                f"SHA256SUMS.txt in {tag} is missing checksums for {arm_dmg} or {intel_dmg}"
            )

        return {
            "tag": tag,
            "version": ver,
            "build": build,
            "channel": channel,
            "cask_version": f"{ver},{build},{channel}",
            "arm_sha256": arm_sha,
            "intel_sha256": intel_sha,
        }

    raise RuntimeError(f"No valid release with both ARM/Intel DMGs and SHA256SUMS.txt found in {UPSTREAM_REPO}")


def update_cask_content(content: str, release: dict[str, str]) -> str:
    updated, n_ver = re.subn(
        r'^(\s*version\s+)"[^"]+"',
        rf'\1"{release["cask_version"]}"',
        content,
        count=1,
        flags=re.MULTILINE,
    )
    updated, n_arm = re.subn(
        r'^(\s*sha256\s+arm:\s+)"[0-9a-fA-F]{64}"',
        rf'\1"{release["arm_sha256"]}"',
        updated,
        count=1,
        flags=re.MULTILINE,
    )
    updated, n_intel = re.subn(
        r'^(\s*intel:\s+)"[0-9a-fA-F]{64}"',
        rf'\1"{release["intel_sha256"]}"',
        updated,
        count=1,
        flags=re.MULTILINE,
    )

    if (n_ver, n_arm, n_intel) != (1, 1, 1):
        raise RuntimeError(
            f"Unexpected cask structure while updating (matched version={n_ver}, arm={n_arm}, intel={n_intel})"
        )
    return updated


def update_readme_content(content: str, release: dict[str, str]) -> str:
    display = f"`{release['version']} (build {release['build']})`"
    updated, n = re.subn(
        r"(<!--\s*blockintosh:version\s*-->).*?(<!--\s*/blockintosh:version\s*-->)",
        rf"\1{display}\2",
        content,
        count=1,
        flags=re.DOTALL,
    )
    if n != 1:
        raise RuntimeError(f"Expected 1 blockintosh:version marker in README.md, found {n}")
    return updated


def write_github_output(path: str, values: dict[str, str]) -> None:
    with open(path, "a", encoding="utf-8") as fh:
        for key, value in values.items():
            fh.write(f"{key}={value}\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Update Casks/blockintosh.rb from upstream GitHub releases.")
    parser.add_argument(
        "--cask",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "Casks" / "blockintosh.rb",
        help="Path to blockintosh.rb",
    )
    parser.add_argument(
        "--readme",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "README.md",
        help="Path to README.md",
    )
    parser.add_argument("--dry-run", action="store_true", help="Check for updates without modifying files")
    args = parser.parse_args()

    original_cask = args.cask.read_text(encoding="utf-8")
    release = fetch_latest_release()
    updated_cask = update_cask_content(original_cask, release)
    cask_changed = updated_cask != original_cask

    readme_changed = False
    updated_readme = ""
    if args.readme.is_file():
        original_readme = args.readme.read_text(encoding="utf-8")
        updated_readme = update_readme_content(original_readme, release)
        readme_changed = updated_readme != original_readme

    changed = cask_changed or readme_changed

    if not args.dry_run:
        if cask_changed:
            args.cask.write_text(updated_cask, encoding="utf-8")
        if readme_changed:
            args.readme.write_text(updated_readme, encoding="utf-8")

    gh_output = os.environ.get("GITHUB_OUTPUT")
    if gh_output:
        write_github_output(
            gh_output,
            {
                "updated": "true" if changed else "false",
                "tag": release["tag"],
                "version": release["version"],
                "build": release["build"],
                "channel": release["channel"],
                "cask_version": release["cask_version"],
            },
        )

    if changed:
        action = "Would update" if args.dry_run else "Updated"
        targets = [p.name for p, flag in ((args.cask, cask_changed), (args.readme, readme_changed)) if flag]
        print(f"{action} {', '.join(targets)} -> {release['tag']} (cask version {release['cask_version']})")
    else:
        print(f"{args.cask.name} and {args.readme.name} are already up to date ({release['tag']})")

    return 0


if __name__ == "__main__":
    sys.exit(main())
