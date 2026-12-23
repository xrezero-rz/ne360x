# Graphics, Audio, Video, and XUI Pipelines

Verified against Microsoft Xbox 360 XDK 21256.17 (`xenon_gpu_overview.htm`, `predicated_tiling.htm`, `xenon_texture_storage.htm`, `xenon_high_def.htm`, `hlsl_survival_guide.htm`, `atoc_video_overview.htm`, `audio_intro_DeprecatedAudioTechnology.htm`, `audio_intro_Formats.htm`, `audio_overview_xma.htm`, `audio_overview_xmp.htm`, `audio_tools_xmaencode2.htm`, `xui_file_types.htm`, `xui_thread_safety_overview.htm`, `atoc_xui_introduction.htm`, `ui_tools_xuipkg.htm`).

## Graphics: ATI Xenos GPU and Direct3D 9

### Architecture Highlights

- **Clock & units:** 500 MHz GPU, 48 unified shader ALUs, 16 vertex fetch units, 16 texture fetch units. Up to 32 vertex vectors / 64 pixel vectors (2,048 vertices / 4,096 pixels) in flight simultaneously.
- **Ring buffer:** Command submission flows through a ring buffer for CPU/GPU parallelism, supporting up to 8 concurrent sets of render states in the pipeline.
- **10 MB EDRAM (256 GB/sec):** Dedicated high-speed embedded DRAM for back buffer, depth-stencil buffer, and render targets (supports fast hardware MSAA).
- **Key hardware features:** Predicated Tiling, Hierarchical Z & Hierarchical Stencil, Precompiled Command Buffers, hardware Tessellation, Guard/Discard Bands, Primitive Reset Index, Visibility Tests & Conditional Rendering, Gamma Correction, Effects Lite (`FXL`).

### EDRAM and Predicated Tiling

When resolution + render target format + MSAA exceed **10 MB EDRAM** (common at 720p with 4x MSAA or 1080p HDR), use **Predicated Tiling**:

1. Divide screen space into tile rectangles small enough to fit in EDRAM.
2. Direct3D records draw commands into a command buffer without executing immediately.
3. Hardware replays the command buffer per tile, predicating draws on screen-space extent intersection tests, then resolves each tile to GDDR3.

### Texture Storage Constraints

- Unlike the CPU, the GPU **does not remap memory through a page table**. Textures must live in **physically contiguous memory** and meet alignment and tile-size multiples.
- Understand tiled vs linear layouts, non-power-of-two restrictions, packed mipmap chains (especially for small mips, cube maps, and texture arrays) whenever allocating textures manually instead of via D3D/XG helpers.
- Graphics core library for tiling/swizzling/layout math: **`xgraphics.lib`**.

### HLSL and Shaders

- Shader profiles: `xvs_3_0` (vertex) and `xps_3_0` (pixel).
- Current HLSL compiler back-end compiles pre-parsed HLSL **directly to GPU microcode** (supports dynamic branching and Xbox 360 inline microcode extensions), replacing the older DirectX-token intermediate back-end.
- Tools: `fxc.exe` (Effects compiler), `vsa.exe` / `psa.exe` (assemblers), `xsd` (shader disassembler).

### HD Video Recommendations

Since **June 2009**, mandatory TCR requirements for minimum 1280x720, 16:9 aspect ratio, and antialiasing were retired and converted to **recommendations**. Still test TV safe areas, 16:9/16:10, PAL/NTSC 50/60 Hz, and video mode switching (TCR #117).

### Graphics Tools

- `fxc.exe`, `vsa.exe`, `psa.exe`, `xsd` (shaders)
- `FontMaker`, `FontPacker`, `copyglyphs.exe` (bitmap fonts)
- `Bundler` / `UnBundler` (resource bundling)
- `contentexporter.exe`, `MakeXBG` (geometry/scene assets)
- `ptcencode` / `ptcdecode` (PTC texture compression)
- `xbscale` / `xbscale_gui` (scaler emulator)
- `xbcapture.exe` (remote screenshot capture), `xbmovie` (movie capture)
- Xbox 360 Codec Plug-in for Compressonator

## Audio Pipeline

### Deprecated vs Current Audio Stack

| Deprecated (Do Not Start New Code On) | Current Replacement |
| --- | --- |
| `XAudio` (Xbox 360 only) | **`XAudio2`** (`xaudio2.lib`) |
| `DirectSound` (Windows) | **`XAudio2`** (games) / Windows Core Audio (pro audio) |
| `XACT` | **`XACT3`** (`xact3.lib`) |
| `xmaencode.exe` | **`xma2encode.exe`** |

### Supported Audio Formats

- **PCM:** 8-, 16-, 20-, or 24-bit integer (20-bit must be packed in 24-bit containers) or 32-bit float; 1-64 interleaved channels; 1 kHz to 200 kHz. Must use `WAVEFORMATEX` / `WAVEFORMATEXTENSIBLE`.
- **XMA2 (Xbox 360 hardware decode):** Variable compression tailored for Xbox 360 based on WMA Pro. Decoded by dedicated hardware decoder. **Gotcha: XMA/XMA2 content can only be auditioned on the Xbox 360 console, never on Windows.**
- **xWMA:** Software-decoded compression supported on both Xbox 360 and Windows (`xwmaencode.exe`).
- **ADPCM:** Windows only (not Xbox 360 native compressed format).

### Audio Subsystems and Tools

- **Spatial & DSP:** `X3DAudio` (`x3daudio.lib`), `XAPO` / `XAPOFX` (`xapobase.lib`), `XDSP`.
- **Music Player (`XMP`, `xmp.lib`):** Built-in reserved system service decoders for MP3/WMA up to **320 Kbps** (supports custom user soundtracks seamlessly).
- **Voice Chat (`XHV2`, `xhv2.lib`):** Integrates cleanly with `XAudio2` (`qnetxaudio2.lib`).
- **Tools:** `xact3.exe`, `xactbld.exe` (CLI builder), `xma2encode.exe`, `xwmaencode.exe`, `adpcmencode.exe`, `wavmerge.exe`, `audconsole3.exe`.

## Video Playback and Capture

| Technology | Library | Best For | Key Features |
| --- | --- | --- | --- |
| `XMV` / `XMedia2` (`XMV2`) | `xmedia2.lib` | **Local / offline** WMV9 & WMA playback | Full-screen, partial screen, or render-to-texture; ideal for cutscenes & homebrew |
| `XAV` | `xav.lib` | **Online streaming** WMV/WMA | Requires online streaming scenario; supports **PlayReady DRM** |
| `ASF Writer` | - | Capturing gameplay video clips | Exports ASF/WMV clips from gameplay |

Also available: Closed Captioning APIs (`xclosedcaptioning`).

## User Interface: XUI

XUI (Xbox User Interface) is the C handle/message + C++ class-library UI engine powering the Xbox 360 Dashboard and Guide (almost 500 screens localized in 9 languages on a small flash partition). It renders directly onto the title's D3D9 device so UI elements can use multisampling, pixel shaders, skinning, timeline animation, and 3D texture mapping.

### XUI File Types

| Category | Extension | Purpose |
| --- | --- | --- |
| Source / Binary UI | `.xui` | XML source for scenes/skins from XUI Authoring Tool |
| Source / Binary UI | `.xur` | Compiled binary equivalent of `.xui` loaded at runtime |
| Archive | `.xzp` | Compressed package preserving directory layout for runtime resource loading |
| Localization | `.resx` | .NET XML string extraction/translation file |
| Localization | `.xus` | Compiled binary string table (header IDs generated during build) |
| Fonts / Ext | `.ttf`, `.xml` | TrueType fonts (shrink with `xuifont.exe`) & custom class extensions |
| Images | `.bmp`, `.dds`, `.jpg`, `.png` | Textures and icons used by XUI controls |
| Audio | `.wav`, `.xma`, `.xwb`, `.xsb` | `XuiSoundXAudio` (`.wav`/`.xma`) and `XuiSoundXACT` (`.xwb`/`.xsb`) |
| Video | `.wmv` | WMV9 used by `XuiVideo` controls |

### XUI Thread Safety (Critical Gotcha)

- **Most XUI APIs and the XUI message framework are NOT thread-safe.** Never send messages or call accessors (such as `XuiElementSetPosition`) concurrently from multiple threads.
- For background scene loading, create scenes in a **suspended state** (`XuiSceneCreateEx`, `XuiElementSuspend`, `XuiElementIsSuspended`). Suspended elements freeze timelines and receive `XM_SUSPEND`; handlers for `XM_INIT` and `XM_INIT_RESOURCES` must check suspended state before auto-playing audio/video.

### XUI Libraries and Tools

- **Libraries:** `xuirun.lib` (runtime core), `xuirender.lib` (D3D rendering), `xuihtml.lib` (HTML support), `xuivideo.lib` (video controls), plus `xuiruna.lib` / `xuirunad.lib`.
- **CLI & authoring tools:**
  - `XUI Authoring Tool` (visual editor)
  - `xuipkg.exe` (`/A` append, `/O` create, `/U` unpack, `/V` view, `/R` recurse, `/I` index `.xus`, `/D` debug desktop paths, `/XMA quality`, `/NOCONVERT`)
  - `xui2bin.exe` (`.xui` -> `.xur`)
  - `xui2resx.exe` / `resx2xui.exe` / `resx2bin.exe` (localization pipeline)
  - `resxloc.exe` (merge/split `.resx` files)
  - `xuifont.exe` (strip unused glyphs from `.ttf`)
  - `xuiver.exe` (upgrade XUI file version)
