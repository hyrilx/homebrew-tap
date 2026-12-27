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

> Use `brew uninstall --cask --zap <id>` to also remove app data and settings (for Blockintosh, this deletes worlds and profiles in `~/Library/Application Support/BedrockOnMacOS`; for Pinion, this removes launcher state and FineWine runtime in `~/Library/Application Support/Gryph Launcher`).
>
> Note: `maa-finewine` conflicts with upstream `homebrew/cask/maa` (both install `/Applications/MAA.app`) and is ad-hoc signed—install with `brew install --cask --no-quarantine hyrilx/tap/maa-finewine` if Gatekeeper blocks first launch.

## Casks

| Name | Source | ID | Version |
| :--- | :--- | :--- | :--- |
| [Blockintosh](https://blockintosh.org/) | [`multision/BedrockOnMacOS`](https://github.com/multision/BedrockOnMacOS) | `blockintosh` | <!-- blockintosh:version -->`0.7.1 (build 85)`<!-- /blockintosh:version --> |
| [Pinion](https://github.com/DanielZhangyc/Pinion) | [`DanielZhangyc/Pinion`](https://github.com/DanielZhangyc/Pinion) | `pinion` | <!-- pinion:version -->`0.4.1`<!-- /pinion:version --> |
| [MAA (FineWine)](https://github.com/DanielZhangyc/MaaMacGui) | [`DanielZhangyc/MaaMacGui`](https://github.com/DanielZhangyc/MaaMacGui) | `maa-finewine` | <!-- maa-finewine:version -->`finewine-v6.23.4`<!-- /maa-finewine:version --> |

## Auto-Update

GitHub Actions workflows check upstream releases every 6 hours (and support manual `workflow_dispatch`), verify SHA256 checksums, and automatically update both the cask files and versions in this `README.md`:

- `.github/workflows/update-blockintosh.yml` → [`multision/blockintosh-releases`](https://github.com/multision/blockintosh-releases/releases)
- `.github/workflows/update-pinion.yml` → [`DanielZhangyc/Pinion`](https://github.com/DanielZhangyc/Pinion/releases)
- `.github/workflows/update-maa-finewine.yml` → [`DanielZhangyc/MaaMacGui`](https://github.com/DanielZhangyc/MaaMacGui/releases)

You can also test the updaters locally:

```bash
python3 scripts/update_blockintosh.py --dry-run
python3 scripts/update_pinion.py --dry-run
python3 scripts/update_maa_finewine.py --dry-run
```
