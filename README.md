# hyrilx/homebrew-tap

Personal Homebrew tap for macOS applications.

## Tap

Add and trust this tap once before installing any cask:

```bash
brew tap hyrilx/tap
brew trust hyrilx/tap # Required on Homebrew 7+ for third-party taps
```

Then install, upgrade, or uninstall any cask by its `ID`:

```bash
brew install --cask <id>
brew upgrade --cask <id>
brew uninstall --cask <id>
```

> Use `brew uninstall --cask --zap <id>` to also remove app data and settings (for Blockintosh, this deletes worlds and profiles in `~/Library/Application Support/BedrockOnMacOS`).

## Casks

| Name | Source | ID | Version |
| :--- | :--- | :--- | :--- |
| [Blockintosh](https://blockintosh.org/) | [`multision/BedrockOnMacOS`](https://github.com/multision/BedrockOnMacOS) | `blockintosh` | <!-- blockintosh:version -->`0.7.1 (build 85)`<!-- /blockintosh:version --> |

## Auto-Update

A GitHub Actions workflow (`.github/workflows/update-blockintosh.yml`) checks [`multision/blockintosh-releases`](https://github.com/multision/blockintosh-releases/releases) every 6 hours (and supports manual `workflow_dispatch`), verifies checksums from `SHA256SUMS.txt`, and automatically updates both `Casks/blockintosh.rb` and the version in this `README.md`.

You can also test the updater locally:

```bash
python3 scripts/update_blockintosh.py --dry-run
```
