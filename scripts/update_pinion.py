#!/usr/bin/env python3
"""Sync Casks/pinion.rb with the latest DanielZhangyc/Pinion release."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

UPSTREAM_REPO = "DanielZhangyc/Pinion"
RELEASES_API = f"https://api.github.com/repos/{UPSTREAM_REPO}/releases?per_page=10"
TAG_RE = re.compile(r"^v?(\d+(?:\.\d+)+)$")
SHA256_LINE_RE = re.compile(r"^([0-9a-fA-F]{64})\s+\*?(.+?)\s*$")
DIGEST_RE = re.compile(r"^sha256:([0-9a-fA-F]{64})$")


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


def normalize_asset_name(name: str) -> str:
    return Path(name).name.replace(" ", ".")


def parse_sha256sums(text: str) -> dict[str, str]:
    sums: dict[str, str] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        match = SHA256_LINE_RE.match(line)
        if match:
            digest, filename = match.group(1).lower(), normalize_asset_name(match.group(2))
            sums[filename] = digest
    return sums


def parse_asset_digest(asset: dict) -> str | None:
    digest = asset.get("digest")
    if not isinstance(digest, str):
        return None
    match = DIGEST_RE.match(digest.strip())
    return match.group(1).lower() if match else None


def fetch_latest_release() -> dict[str, str]:
    releases = json.loads(github_get(RELEASES_API).decode("utf-8"))
    for release in releases:
        if release.get("draft") or release.get("prerelease"):
            continue

        tag = release.get("tag_name", "")
        match = TAG_RE.match(tag)
        if not match:
            continue

        ver = match.group(1)
        dmg_name = f"Pinion.{ver}.arm64.dmg"
        assets = {a["name"]: a for a in release.get("assets", [])}
        if dmg_name not in assets:
            continue

        api_sha = parse_asset_digest(assets[dmg_name])
        sums_sha: str | None = None
        if "SHA256SUMS" in assets:
            sums_text = github_get(
                assets["SHA256SUMS"]["browser_download_url"],
                accept="application/octet-stream",
            ).decode("utf-8")
            sums = parse_sha256sums(sums_text)
            sums_sha = sums.get(normalize_asset_name(dmg_name))
            if not sums_sha:
                raise RuntimeError(f"SHA256SUMS in {tag} is missing checksum for {dmg_name}")

        if api_sha and sums_sha and api_sha != sums_sha:
            raise RuntimeError(
                f"Checksum mismatch for {dmg_name} in {tag}: SHA256SUMS={sums_sha} vs API={api_sha}"
            )

        sha256 = sums_sha or api_sha
        if not sha256:
            raise RuntimeError(f"Could not determine SHA256 checksum for {dmg_name} in {tag}")

        return {
            "tag": tag,
            "version": ver,
            "sha256": sha256,
        }

    raise RuntimeError(f"No valid release with arm64 DMG found in {UPSTREAM_REPO}")


def update_cask_content(content: str, release: dict[str, str]) -> str:
    updated, n_ver = re.subn(
        r'^(\s*version\s+)"[^"]+"',
        rf'\1"{release["version"]}"',
        content,
        count=1,
        flags=re.MULTILINE,
    )
    updated, n_sha = re.subn(
        r'^(\s*sha256\s+)"[0-9a-fA-F]{64}"',
        rf'\1"{release["sha256"]}"',
        updated,
        count=1,
        flags=re.MULTILINE,
    )
    if (n_ver, n_sha) != (1, 1):
        raise RuntimeError(
            f"Unexpected cask structure while updating (matched version={n_ver}, sha256={n_sha})"
        )
    return updated


def update_readme_content(content: str, release: dict[str, str]) -> str:
    display = f"`{release['version']}`"
    updated, n = re.subn(
        r"(<!--\s*pinion:version\s*-->).*?(<!--\s*/pinion:version\s*-->)",
        rf"\1{display}\2",
        content,
        count=1,
        flags=re.DOTALL,
    )
    if n != 1:
        raise RuntimeError(f"Expected 1 pinion:version marker in README.md, found {n}")
    return updated


def write_github_output(path: str, values: dict[str, str]) -> None:
    with open(path, "a", encoding="utf-8") as fh:
        for key, value in values.items():
            fh.write(f"{key}={value}\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Update Casks/pinion.rb from upstream GitHub releases.")
    parser.add_argument(
        "--cask",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "Casks" / "pinion.rb",
        help="Path to pinion.rb",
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
            },
        )

    if changed:
        action = "Would update" if args.dry_run else "Updated"
        targets = [p.name for p, flag in ((args.cask, cask_changed), (args.readme, readme_changed)) if flag]
        print(f"{action} {', '.join(targets)} -> {release['tag']} (cask version {release['version']})")
    else:
        print(f"{args.cask.name} and {args.readme.name} are already up to date ({release['tag']})")

    return 0


if __name__ == "__main__":
    sys.exit(main())
