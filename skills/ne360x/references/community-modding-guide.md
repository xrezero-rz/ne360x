# Community Modding, Porting Checklist, Diagnostics, and Library Index

Practical bridge between official Microsoft XDK 21256.17 documentation and real-world Xbox 360 homebrew/RGH/porting workflows. Items specifically labeled **[Community]** reflect standard homebrew ecosystem practice rather than official XDK documentation.

## Target Environment Matrix

| Environment | Usable RAM | Debug Libs (`*d.lib`) | `/AdditionalTitleMemory:` | Typical Launch Flow |
| --- | --- | --- | --- | --- |
| Retail console (unmodded) | ~480 MB | No | No (crashes) | Signed disc / LIVE |
| RGH / JTAG / BadUpdate **[Community]** | ~480 MB | No (avoid) | No (crashes) | Unsigned `.xex` / GOD / STFS via Aurora, Freestyle, or DashLaunch |
| Standard XDK | ~480 MB | Yes (dev only) | No (crashes) | Xbox 360 Neighborhood / `XBECopy` |
| XDK-GB / XDK S | Up to ~992 MB (480 + debug bank) | Yes (dev only) | Yes (prototyping only) | Xbox 360 Neighborhood |

**Golden rule for community releases:** Always compile and test final builds as **Release** targeting **512 MB** with retail/release libraries (never `xapilibd.lib`, `d3d9d.lib`, `xnetd.lib`, `xonlined.lib`, `nuiapid.lib`, `xaudiod2.lib`, or `xuirunad.lib`).

## 8-Step PC / x86 to Xbox 360 Porting Checklist

1. **Endianness audit (Big-Endian Xenon):** Byte-swap every multibyte integer, float, double, UTF-16 string, audio header, and custom archive field read from Little-Endian PC files or network packets. Verify structs with compile-time `static_assert` size checks.
2. **Alignment audit:** Naturally align scalars, align VMX128 vectors to 16 bytes (remember bottom 4 bits are silently ignored), and keep hot integer reads/writes from straddling 32-byte boundaries (avoids 40-60 cycle microcode penalties). Pad contended atomics to 128 bytes.
3. **Memory & EDRAM budget:** Cap total working set well under 480 MB (leave headroom for fragmentation and XAPI/XUI heaps). Fit render targets + depth + MSAA inside **10 MB EDRAM** or enable **Predicated Tiling**. Allocate textures physically contiguously via D3D/XG helpers.
4. **Threading & core pinning:** Keep the primary loop/coordinator on **Core 0** (threads 0-1, 0% OS reservation). Spread heavy worker jobs across Cores 1-2 (threads 2-5), accounting for the 1 ms/frame (60 Hz) or 1.2 ms/frame (50 Hz) Guide slice and L1 cache dirtying. Use `__lwsync`/PowerPC barriers instead of x86 ordering assumptions.
5. **Compiler compatibility:** Backport C++11/14/17/20 constructs unsupported by the Visual C++ 2010 front-end (for example, avoid assuming full `constexpr`, range-for, `enum class`, or modern STL headers; double-check `nullptr` support in your exact build). Match all `.lib` and CRT versions to the same XDK release.
6. **Filesystem & paths:** Convert `/` to `\`, mount relative to `game:\` (and `cache:\` via `XMountUtilityDrive` if needed), avoid assuming direct retail `hdd:\` write access outside `XContent` APIs, and keep filenames <= **40 chars** if they will ever be packaged in `STFS`.
7. **Asset conversion:**
   - Textures -> tiled DDS / packed mipmaps (`xgraphics.lib` / `Bundler` / Compressonator plugin).
   - Audio -> `XMA2` via `xma2encode.exe` (console test required!) or `xWMA` via `xwmaencode.exe`.
   - Video -> WMV9 for `XMV2` (`xmedia2.lib`) offline playback.
   - UI -> `.xui` compiled to `.xur` / `.xzp` + `.xus` string tables (`xuipkg.exe`, `xui2bin.exe`, `xuifont.exe`).
8. **Packaging & Release test:** Generate `.xex` via `imagexex.exe` with a clean `/TITLEID:` (and `/lankey:` for System Link). Package achievements/SPA/DLC/TU with `XLAST` + `BLAST` (or `spac.exe` if used). Test on actual 512 MB hardware in Release configuration (check 720p/1080p, 50/60 Hz, Guide overlay responsiveness, and storage unplugging).

## Quick Diagnostic Playbook

| Symptom | Most Likely Cause | First Check / Fix |
| --- | --- | --- |
| Crashes instantly on RGH/retail but works on XDK-GB | Debug-only memory or debug lib | Remove `/AdditionalTitleMemory:`, replace `*d.lib` with release libs, check total RAM < 480 MB |
| Subtle data corruption in math/SIMD or custom files | Unaligned VMX128 or unswapped Little-Endian data | Enforce 16-byte alignment (`__declspec(align(16))`), audit byte-swapping on structs/headers |
| Unexplained CPU slowdown with no obvious hot function | Misaligned integers crossing 32B boundary, TLB thrashing, or Core 1-2 stall | Check microcoded instruction counters, switch large arenas to 64 KB/16 MB pages, pin critical loop to Core 0 |
| Random crash when updating UI from worker thread | XUI is not thread-safe | Marshal all XUI calls to one UI thread; load background scenes in Suspended State (`XuiSceneCreateEx`) |
| Garbled or stretched textures | Missing tiling/alignment or non-contiguous allocation | Create via D3D/XG APIs or tile/untile properly with `xgraphics.lib` |
| Audio silent on PC test but fine on console (or fails to load) | `XMA2` cannot be decoded on Windows | Audition `XMA2` directly on Xbox 360 hardware, or use `xWMA`/`PCM` during PC-side prototyping |
| `XLAST` accepts project then fails at build | Invalid characters, long names, or shared folder | Remove spaces/dashes in node names (use `_`), keep filenames <= 40 chars, isolate project in its own folder |
| Gamerscore/achievement counts disagree | Mismatched local `spa.bin` vs cached/LIVE SPA | Verify exact matching `spa.bin` + `spa.h` rebuilt together and embedded/placed at package root |
| Rich Presence float value never updates | Known XLAST bug for Float/LongFloat | Delete and recreate the Rich Presence string in XLAST |
| `XHttp` HTTPS request fails on arbitrary URL | Unconfigured endpoint | On XDK/retail, Xbox 360 rejects unconfigured public HTTPS endpoints; verify endpoint policy and SSL/TLS setup |
| Build fails on `xdk` link errors or odd CRT crashes | Mixed XDK releases | Rebuild everything against one consistent XDK installation (TCR #008) |

## Complete SDK `.lib` Quick-Reference Index

All library names below are verified from XDK 21256.17 documentation (omit `*d.lib` debug variants in final retail/RGH builds):

- **Graphics & Video:** `d3d9.lib`, `d3dx9.lib`, `d3d9ltcg.lib`, `d3dxof.lib`, `xgraphics.lib`, `xmedia2.lib` (current `XMV2`), `xmedia.lib` (legacy), `xav.lib` (streaming + PlayReady), `xcam.lib` (camera).
- **Audio & Voice:** `xaudio2.lib` (current), `xact3.lib` (current), `x3daudio.lib`, `xapobase.lib`, `xmaencoder.lib`, `xwmaencoder.lib`, `xwmadecode.lib`, `xmp.lib`, `xhv2.lib`, `qnetxaudio2.lib` (avoid deprecated `xaudio.lib`, `xact.lib`, `xhv.lib`).
- **XUI:** `xuirun.lib`, `xuirender.lib`, `xuihtml.lib`, `xuivideo.lib`, `xuiruna.lib`.
- **System & Core:** `xapilib.lib`, `xbdm.lib` (dev kit only), `xcompress.lib`, `vcomps.lib` (OpenMP), `tracerecording.lib`, `xsim.lib` (testing), `st.lib`, `xmcore.lib`.
- **Networking & LIVE:** `xnet.lib`, `xonline.lib`, `qnet.lib`, `xrnm.lib`, `xrnms.lib`, `xhttp.lib`, `xauth.lib`, `xjson.lib`, `xparty.lib`, `xavatar2.lib`, `xsocialpost.lib`, `xtms.lib`.
- **Input & SmartGlass:** `xinput2.lib`, `xffb.lib`, `xime.lib`, `xmic.lib`, `xbc.lib` (SmartGlass).
- **Kinect / NUI:** `nuiapi.lib`, `nuihandles.lib`, `nuiaudio.lib`, `nuispeech.lib`, `nuifitnessapi.lib`, `xedfile.lib`, `xstudio.lib`.

## Scope Note for Community Use

This skill covers legitimate homebrew development, porting, modding, localization, diagnostics, preservation, and XDK technical reference. When a user asks about piracy, stolen keyvaults/signing keys, bypassing copy protection, or cheating on live services, decline briefly and direct them toward legitimate RGH/homebrew/dev-kit workflows instead.
