# Packaging (XLAST/BLAST), LIVE, Networking, Input, and TCRs

Verified against Microsoft Xbox 360 XDK 21256.17 (`xbox_tool_xlast.htm`, `xbox_tool_xlast_intro.htm`, `Achievement_Unlocked_Game_Configuration.htm`, `achievements_best_practices.htm`, `profiles_tools_blast.htm`, `xlast_content_packages_types.htm`, `Title_Updates_on_Xbox_360.htm`, `publish_overview_digital_assets_requirements.htm`, `xbox_secure_network_library_overview_xsnl.htm`, `Troubleshooting_HTTPS_in_the_XDK.htm`, `live_overview_liveenvironments.htm`, `system_XInput2_overview.htm`, `Xbc_Intro.htm`, `natural_input_Tools_xbpg.htm`, `xbox360_tcrs.htm`).

## XLAST vs Game Configuration Tool vs BLAST vs `spac.exe`

| Dimension | `XLAST` (`.xlast`) | `Game Configuration Tool` (`.gameconfig`) | `BLAST` (`blast`) / `spac.exe` |
| --- | --- | --- | --- |
| Best use case | Local/offline projects, homebrew/RGH, quick content/TU authoring | Official licensed Xbox LIVE / GDN certification & post-launch updates | Automated CLI builds & CI pipelines |
| Offline capability | Fully offline (ships inside XDK) | Has local `.gameconfig` mode, designed around PartnerNet / Production validation | Offline CLI |
| Outputs | `.spa` / `spa.bin`, `spa.h`, content packages, Title Updates | `.spa.bin`, `spa.h`, `ArcadeInfo.xml` (for Arcade), uploaded LIVE config | Packages (`BLAST`) or `.spa.bin`/`spa.h` (`spac.exe`) |
| Validation model | Basic build-time checks | Strict versioned validation (`Base Game`, `Title Update`, `Game Add-on`, `SKU`, `Config Only Update`) against PartnerNet/Production/local base | Build-time only |
| Official status | Deprecated by Microsoft for official game config since August 2010 | Historical official replacement (inside `Xbox LIVE Publishing Toolkit` on GDN) | `BLAST` is in XDK docs; `spac.exe` is used in SDK/community builds |

### Naming Disambiguation

- **`Xbox LIVE Game Configuration Tool` GUI `.exe` filename:** Not documented anywhere in the XDK 21256.17 help archive (it shipped separately inside the `Xbox LIVE Publishing Toolkit` from GDN).
- **`gc.exe`:** Appears in XDK docs, but it is the **deprecated Kinect Grammar Compiler**, NOT the Game Configuration Tool. Replaced by `xbpg.exe` in March 2010.
- **`spac.exe`:** Separate command-line SPA compiler used in SDK sample workflows and community homebrew builds to generate `spa.bin`/`spa.h`.
- **`GameConfigEditor.exe`:** Belongs to modern **Microsoft GDK** (`MicrosoftGame.config`), **not** Xbox 360.

## BLAST Command-Line Syntax

```text
blast projectfilename.xlast [/build:{DVD|Live}] [/clean]
  [/install:{Local|Downloader}] [/x xboxname] [/L:level] [/nologo] [/?]
```

- `/build:Live` is default; use `/build:DVD` for disc distribution.
- `/install:Local` is default; installs package to console in Xbox 360 Neighborhood (or `/x xboxname`).
- `/L:level` (Title Updates only): `0` = highest compression / slowest build, `3` = lowest compression / fastest build.

## XLAST Known Issues and Traps

1. **One project per folder:** Avoid placing multiple XLAST projects in the same directory; shared files can collide/corrupt.
2. **Node naming:** XLAST permits spaces and dashes during creation, then **fails during build**. Use only alphanumeric characters and underscore (`_`).
3. **40-character filename cap:** Longer filenames are accepted in the UI and fail only at build time.
4. **Rich Presence bug:** Presence strings containing `Float` or `LongFloat` fail to update properly when properties change. Workaround: delete and recreate the presence string.
5. **Caption button size (UI bug):** On Windows Control Panel Display settings, keep caption button size >= 16 or some XLAST options (e.g., multi-language) disappear.
6. **Original Xbox mismatch:** Never open original Xbox XLAST files in Xbox 360 XLAST (it opens them, then crashes/shuts down on close).
7. **Image rules:** Legacy Marketplace title image required 420x95 PNG; **all PNGs in content packages must strip metadata**.

## Content Packages, Title Updates, and Digital Assets

- **Content package types (XLAST):** Avatar Items, Demos, Gamer Pictures, In-Game Content, Thematic Skins, Trailers, Video, XeArcade.
- **Embedded SPA rule:** Any content package adding achievements, contexts, or game configuration must include **`spa.bin` in the package root**.
- **Title Updates:** Differential patches downloaded/stored locally and applied **in memory at launch** by the system updater (highest installed version wins).
- **Digital asset requirements:**
  - Box Art: `584x700 JPEG` (no ratings logo on global image)
  - Background: `1920x1080 JPEG`
  - Logo: `330x75 PNG` (transparent)

## Achievements, Gamerscore, and Game Config Limits

Rules updated **December 2012** (`achievements_best_practices.htm`, `profiles_contexts_overview.htm`):

| Title Type | Base Achievements | Base Gamerscore | DLC Rules |
| --- | --- | --- | --- |
| Standard Retail Title | 5-50 | 1,000 G (all unlockable with no extra purchase) | Paid DLC only, max 1x/calendar quarter, <=10 ach / <=250 G per pack, up to 5 times (+50 ach / +1,250 G max) |
| Xbox LIVE Arcade | 5-30 | 400 G | Must ship PDLC ach inside PDLC `spa.bin`, not base game's `spa.bin` |

- **Contexts:** Up to **1,000 contexts** per game, up to **100 values** per context. Switching executables via `XLaunchNewImage` clears tracked contexts/properties.
- **Gamerscore mismatch debugging:** Offline vs online Guide values diverge when local embedded `spa.bin` defines different achievements than cached/LIVE SPA data. Keep local and service SPA versions strictly synced.

## Networking and LIVE Services

- **LIVE Environments:** `PartnerNet` (dev testing), `CertNet` (Microsoft certification), `ProductionNet` (retail Xbox LIVE). (All official Microsoft GDN/PartnerNet workflows are historical post-shutdown/legacy.)
- **Secure Network Library (`XNet` / SNL):** `xnet.lib` / `xonline.lib` (`xonline` includes `xnet`). **IPv4 only.** Every packet gets an authenticating hash; full payload encryption is required for non-voice/non-video data. Debug versions (`xnetd.lib`, `xonlined.lib`) are **dev-only** and must not ship.
- **Other networking APIs:** `Winsock`, `XRNM` (`xrnm.lib`, `xrnms.lib`), `QNet` (`qnet.lib`, `qnetxaudio2.lib`), `XAuth` (`xauth.lib`, XSTS tokens), `XJSON` (`xjson.lib`), `Endpoint Discovery`, `XLSP`.
- **`XHttp` (`xhttp.lib`) & HTTPS:** Uses SSL/TLS with the async `DoWork` model. **Unlike a PC browser, Xbox 360 cannot connect to arbitrary public HTTPS domains**; endpoints had to be pre-configured for the title.
- **Social/Marketplace:** `XSocialPost` (`xsocialpost.lib`), Cloud Saved Games, TrueSkill Matchmaking, `XParty` (`xparty.lib`), `Avatars v2` (`xavatar2.lib`). Sept 2013 Marketplace APIs: `XMarketplaceCreateCurrencyOfferEnumerator` and `XMarketplaceCreateCurrencyOfferEnumeratorByOffering` (local currency strings replacing `dwPointsPrice`).
- **Network tools:** `NEWT` (latency/loss emulator), `NetMon`, `netgrove.exe`, `xbnetstat`, `XNetConfig`.

## Input Devices and Kinect (NUI)

- **`XInput`:** Standard Xbox 360 controller, rumble, headset voice.
- **`XInput2` (`xinput2.lib`):** Broader variety of game controllers with device capability querying.
- **Other peripherals:** Force Feedback (`xffb.lib`), `XIME` (`xime.lib`, `ximecandidatefilter.exe`, `jpimedic2xe.exe`), `XMic` (`xmic.lib`).
- **Xbox SmartGlass (`xbc.lib`):** Message bridge between console title and HTML5 companion apps.
- **Kinect / NUI:** `nuiapi.lib`, `nuihandles.lib`, `nuiaudio.lib`, `nuispeech.lib`, `nuifitnessapi.lib`, `xedfile.lib`, `xstudio.lib`. Tools: `xbpg.exe` (replaces `gc.exe`), `xbspeechprep.exe`, `xbspeechlab.exe`, `NUIView`, `Visual Gesture Builder`, `Xbox Studio`, `hoctrainer.exe`, `traingesture.exe`, `generatelabeledexamples.exe`, `xedtobvh.exe`.

## TCR Compliance Highlights (December 2014, v3.4a)

Total: **76 TCRs across 20 categories** (`BAS`: 7, `VID`: 4, `AUD`: 1, `UI`: 4, `NUI`: 11, `PER`: 1, `TID`: 1, `VCP`: 1, `STR`: 6, `GC`: 1, `CP`: 2, `LC`: 4, `GP`: 4, `SA`: 4, `MPS`: 8, `CMTV`: 7, `NET`: 4, `XLSP`: 1, `DEM`: 2, `XLA`: 3).

Key rules valuable even for homebrew quality:

- **#001 (`BAS`) Game Stability:** No hangs, unintentional data loss, crashes, or unexpected reboots.
- **#008 (`BAS`) XDK Version:** All linked libs, CRT, compiler, and linker must come from the exact same XDK release.
- **#014 (`BAS`) Debug Output:** No `OutputDebugString`, network spam, or debug files in retail builds.
- **#015 (`BAS`) Sign-in Changes:** Handle profile sign-in/sign-out cleanly during gameplay.
- **#022 (`VID`) System UI Frame Rate:** System UI/Guide must be able to render at least every **66 ms** (~15 FPS minimum) in all areas.
- **#024 (`AUD`) Background Music:** Respect user `XMP` music playback.
- **#047-#051, #118 (`STR`) Storage:** Handle save warnings, missing/removed storage devices, and save dependencies gracefully.
- **#073 (`SA`) Achievements:** All base-game achievements must be unlockable without additional purchases.
- **#117 (`VID`) Video Modes:** Support video output packs, modes, and resolutions without hard-coded assumptions.
