cask "blockintosh" do
  arch intel: "-Intel"

  version "0.7.1,85,beta"
  sha256 arm:   "9ef6ec86dc85e0d5815e9ce3b799a64b7c1c54b067e3f44225f0cadb7398f9f4",
         intel: "427dcfb6a7f38def6a0a2438b342c6c420233cc343bf02cbc0f9059bd0e6523c"

  on_arm do
    app "Blockintosh.app"
  end
  on_intel do
    app "Blockintosh Intel.app"
  end

  url "https://github.com/multision/blockintosh-releases/releases/download/v#{version.csv.first}-#{version.csv.third}.#{version.csv.second}/Blockintosh#{arch}-#{version.csv.first}-build#{version.csv.second}.dmg",
      verified: "github.com/multision/blockintosh-releases/"
  name "Blockintosh"
  desc "Native launcher for Minecraft Bedrock, Java, Dungeons, and Legends"
  homepage "https://blockintosh.org/"

  livecheck do
    url "https://github.com/multision/blockintosh-releases/releases"
    regex(/^v?(\d+(?:\.\d+)+)-([a-z]+)\.(\d+(?:\.\d+)*)$/i)
    strategy :github_releases do |json, regex|
      json.map do |release|
        next if release["draft"]

        match = release["tag_name"]&.match(regex)
        next if match.blank?

        "#{match[1]},#{match[3]},#{match[2]}"
      end
    end
  end

  auto_updates true
  depends_on macos: :sequoia

  zap trash: [
    "~/Library/Application Support/BedrockOnMacOS",
    "~/Library/Caches/dev.bedrockonmacos.launcher",
    "~/Library/HTTPStorages/dev.bedrockonmacos.launcher",
    "~/Library/Preferences/dev.bedrockonmacos.launcher.plist",
    "~/Library/Saved Application State/dev.bedrockonmacos.launcher.savedState",
  ]
end
