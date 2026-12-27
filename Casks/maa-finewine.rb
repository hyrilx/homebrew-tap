cask "maa-finewine" do
  version "6.23.4"
  sha256 "ad28e5d5648cfd853940f56299d0595cbdc1bb562a9920b2f364c9635d63448a"

  url "https://github.com/DanielZhangyc/MaaMacGui/releases/download/finewine-v#{version}/MAA-finewine-v#{version}-macos-arm64.zip"
  name "MAA (FineWine)"
  desc "Arknights assistant with FineWine background automation support"
  homepage "https://github.com/DanielZhangyc/MaaMacGui"

  livecheck do
    url :url
    regex(/^finewine-v?(\d+(?:\.\d+)+)$/i)
    strategy :github_releases do |json, regex|
      json.map do |release|
        next if release["draft"] || release["prerelease"]

        match = release["tag_name"]&.match(regex)
        next if match.blank?

        match[1]
      end
    end
  end

  conflicts_with cask: "maa"
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "MAA.app"

  zap trash: [
    "~/Library/Caches/com.hguandl.MeoAsstMac",
    "~/Library/HTTPStorages/com.hguandl.MeoAsstMac",
    "~/Library/Preferences/com.hguandl.MeoAsstMac.plist",
    "~/Library/Saved Application State/com.hguandl.MeoAsstMac.savedState",
  ]

  caveats <<~EOS
    MAA (FineWine) is ad-hoc signed. If macOS Gatekeeper blocks launch, run:
      xattr -dr com.apple.quarantine /Applications/MAA.app
    or install with:
      brew install --cask --no-quarantine hyrilx/tap/maa-finewine

    Before connecting to Pinion's MAA mode, grant Screen Recording permission
    to MAA.app and set Arknights in-game UI scaling to 100%.
  EOS
end
