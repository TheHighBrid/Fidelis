# Current-main fresh preview install and real regional export · #194

Fixed existing F15 install/workflow criteria reused from #147, with source main
`3bbf79224a9a7086eaf1641adf0cb97222af14f5`. No acceptance thresholds, corpus split,
backend scope or final release approval changed. Apple M1 8GB, macOS27.3 arm64,
existing CPython3.12.16; actual local Vulkan NCNN RealeSR-general-v3 inference.

## Archive and clean environment

Built both preview archives with the repository packaging script; contents audits
passed. Tar SHA256 `2b8174fdbc49e01f40afc5057256fc3454bf00a8681465f6666baa36c2d9d4aa`;
ZIP SHA256 `84af514f88ed06117c7b4f4257ecf4714aa95467609f5aa2fd893765bcc923fb`.
New extraction contains no inherited environment. Recovered22 exact locked wheels
using free package downloads, then installed from that local wheelhouse through
the extracted documented installer. Receipt is `dependency_environment_ready`;
local pip consistency/import/version checks pass. Lock SHA256
`1fb2765bfc9d6aad44bc6be1c1cbb04016b29d8d4b2e557e02a5629b116af595`.
No new dependency version chosen; preparation used network, installation used no
index/cache. Machine networking was not physically disabled. Existing Python,
native binary and model were staged separately; this is not whole-machine setup.

## Actual import → preset → region → export

Approved mel014 diagnostic source331×494, SHA256
`bd1249a6e7ea02a231d199035a578d1b391815f8e57389aec2de1c28ebacb91b`.
This source has known calibration exposure; no untouched held-out claim.
Extracted application's loopback HTTP `/api/upscale` with `Fast_Fidelity`,
`RealeSR-general-v3`, text preservation and wavelet colour produced1324×1976
in5.05445seconds. Actual model param hash
`ce766e261369b911c3f3f607266380e6e6133e82699fed5e3b3afa07482c34c1`,
weights `01450f4a79b81c0f1f3eeefc31121167886125c25e41a6d4773e8ec8062528a1`;
native binary `c1c35d92079085de96b9d547fd7e4464bc8a2e9ccf28d7b8c712d72ade91b7cc`.
Packaged preview wrapper stages only that cleared model; separate isolated home.

First regional request rejected the bicubic base retaining embedded ICC. The
follow-up captured HTTP400 `Normalize colour and remove transparency before
importing`; failed receipts/base retained. No inference was repeated. Explicit
LittleCMS conversion from embedded `sRGB IEC61966-2.1` to sRGB changed zero source
pixels, then declared4× bicubic scaling generated metadata-free RGB8 working base.
This respects the regional input contract rather than silently removing colour
information. Real model output reused unchanged as aligned texture pass.

`luxury_apparel` import with explicit confidence/protected/fabric masks, followed
by fabric0.6, skin/hair0 and edge_protection0 reblend, saved revision2 and exported
PNG. Actual checks at native1324×1976:

- 588,000 protected pixels: zero mismatches against normalized base.
- 1,548,224 unknown-region pixels: zero mismatches against base.
- 471,259 allowed fabric pixels differ from base.

Regional follow-up took2.47513seconds, excluding earlier preset inference and
startup attempts. Export SHA256
`a6d832d94b72c438a781e3973a6462cfe479fe7787b101e1fd5802af2ec07c9b`.
Separate preset/base/export files retained; no collage or visual-quality score.
Owned service stopped after each attempt; localhost8766 refuses connection.

## Evidence and limits

Private root `/Users/tyf12/melato-corpus/fidelis/release-evidence/3bbf792-fresh-install/`:
archives, new extraction and install receipt/log,22-wheel wheelhouse, scripts,
failed/successful workflow receipts, colour receipt, masks, separate outputs.
`evidence-index.json` binds43 artifacts. Native runtime/model are existing local
files referenced and hashed separately, not bundled into source archives.

This refreshes clean-install and real API workflow evidence for current code.
Browser gestures, physical Android/iOS, representative quality, SDXL denoising,
model distribution scope, corpus/source isolation, blind humans and final creative/
release approval remain open. Vega remained stopped throughout. Initial packaging
preparation failed on missing parent directory; created that parent and rebuilt.
Project environment lacks pip; wheel preparation used the existing isolated task
Python with pip, without modifying the project environment.
