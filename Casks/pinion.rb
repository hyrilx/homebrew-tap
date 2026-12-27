cask "pinion" do
  version "0.4.1"
  sha256 "b4fb14ff1cec653839af8639c5eebfb4c0a54c663a2f692fe9ecd64d79a6178d"

  url "https://github.com/DanielZhangyc/Pinion/releases/download/v#{version}/Pinion.#{version}.arm64.dmg"
  name "Pinion"
  desc "Unofficial Hypergryph game launcher for Apple Silicon Macs"
  homepage "https://github.com/DanielZhangyc/Pinion"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on arch: :arm64
  depends_on macos: :sequoia

  app "Pinion.app"

  zap trash: [
    "~/Library/Application Support/Gryph Launcher",
    "~/Library/Caches/dev.yuchenzhang.gryphlauncher",
    "~/Library/Caches/Gryph Launcher",
    "~/Library/HTTPStorages/dev.yuchenzhang.gryphlauncher",
    "~/Library/Logs/Gryph Launcher",
    "~/Library/Preferences/dev.yuchenzhang.gryphlauncher.plist",
    "~/Library/Saved Application State/dev.yuchenzhang.gryphlauncher.savedState",
  ]

  caveats do
    requires_rosetta
  end
end
