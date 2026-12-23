# Toolchain, XEX Building, Filesystems, and Core Utilities

Verified against Microsoft Xbox 360 XDK 21256.17 (`xdk_whats_new.htm`, `xdk_10feb_whats_new.htm`, `xenon_compiler_technology.htm`, `xbox360_build_profiling_best_practices.htm`, `dev_overview_files.htm`, `dev_overview_filenames.htm`, `Kernel_File_Systems.htm`, `XMountUtilityDrive.htm`, `XMountUtilityDriveEx.htm`, `dev_tools_imagexex.htm`, `XeMID_format.htm`, `XGD3_CIV_Overview.htm`, `usb_storage_device_support_on_Xbox_360.htm`).

## Compiler and Language Support

- **Front-end:** Visual C++ 2010 (upgraded from VC++ 2005 in the February 2010 XDK).
- **Back-end:** Custom Microsoft optimizing PowerPC back-end; generated code is typically only ~20% larger than x86 (better than typical 30-50% RISC expansion).
- **C++0x partial support (Feb 2010+):**
  - Lambda functions and expressions
  - Rvalue references
  - `static_assert`
  - Updated `auto` keyword
  - Note: `nullptr` appears only once in the entire 11,911-page XDK 21256.17 help (`XFitnessQueryCreateEnumerator.htm`); verify support in your exact project build before adopting modern C++11 idioms broadly.
- **Additional features:** C++ TR1, `restrict` keyword, OpenMP (`vcomps.lib`), VMX128 intrinsics, static code analysis, and Profile-Guided Optimization (`PGO` / `PgoLite`).

## Build and Profiling Best Practices

- **Matching XDK version (TCR #008):** Link all XDK libraries, CRT libraries, compiler, and linker from the exact same XDK release.
- **Important compiler/linker flags:** `/MP` (parallel compile), `/Os` / `/Ot` (size vs speed), `/GL` + `/LTCG` (link-time code generation; do not enable prematurely during debug iteration, do enable for release), `/callcap` and `/fastcap` (instrumentation), `/opt:noicf` (required when profiling so identical functions do not merge ambiguously).
- **Profile Release-like builds, never Debug builds:** Unoptimized code skips inlining and dramatically skews hot-spot measurements.
- **Avoid `printf` in hot runtime loops:** Use lightweight logging or ring buffers during performance testing; strip `OutputDebugString` from retail builds (TCR #014).

## Executable and Symbol Formats

| File Extension | Role |
| --- | --- |
| `.exe` | Intermediate Portable Executable (PE) output from linker before conversion |
| `.xex` | Xbox 360 native executable created by `imagexex.exe` (or Visual Studio XEX step) |
| `.xdb` | Subset symbol file (XTL functions only); required for certification and `APIMon`, **not** shipped on DVD |
| `.pdb` | Full compiler/linker debug symbols for `xkd`/`windbg`/`xbWatson` |
| `.spa` / `spa.bin` | Compiled Xbox Game Configuration binary (achievements, contexts, properties, Rich Presence, stats) |
| `spa.h` | C/C++ header generated alongside `.spa.bin` containing constant IDs |

## ImageXEX (`imagexex.exe`) Reference

Converts PE `.exe` into Xbox 360 `.xex`:

```text
ImageXEX image.exe [/IN:image.exe] [/OUT:image.xex] [/TITLEID:id] [/ALTTITLEID:id]
  [/XEX] [/XAPIHEAP:size] [/baseaddr:addr] [/baseaddrfile:list]
  [/config:configfile] [/error:warn] [/exportnames] [/format:{raw|compressed}]
  [/lankey:key] [/section:name=file,prot] [/workspace:size]
  [/DUMP] [/SPAFILE:out] [/SECTIONNAME:titleid] [/SECTIONFILE:out]
  [/KEYS:keys.bin,password] [/AdditionalTitleMemory:nnn] [/nologo] [/?]
```

Key flags:

- `/TITLEID:identifier`: Unique 32-bit hex title identifier (required for proper saves/achievements/content binding).
- `/ALTTITLEID:id`: Related title ID whose content this executable can access.
- `/format:{raw|compressed}`: Choose compressed for smaller XEX footprint or raw for faster/simpler inspection.
- `/XAPIHEAP:heapsize`: Initial XAPI heap size.
- `/lankey:key`: Required to isolate System Link / LAN sessions between titles.
- `/section:name=filename,protection`: Embed custom sections (such as SPA data).
- `/SPAFILE:`, `/SECTIONNAME:`, `/SECTIONFILE:`: Dump or extract embedded SPA/title sections.
- `/DUMP`: Inspect XEX headers and metadata.
- `/AdditionalTitleMemory:nnn`: Adds `nnn` MB from the debug memory bank on **XDK-GB / XDK S only**. May fail on retail consoles or standard XDKs; never use for retail/RGH releases.

## Filesystems, Naming Limits, and Mount Points

| Filesystem | Location | Max Filename | Notes |
| --- | --- | --- | --- |
| `STFS` | HDD/MU content packages (saves, DLC, LIVE/PIRS/CON) | **40 chars** | Use 40 chars as the safest cross-target limit |
| `FATX` | Console HDD / dev kit storage | **42 chars** (`XCONTENT_MAX_FILENAME_LENGTH`) | Immediate (non-deferred) writes prevent power-loss corruption; not directly exposed to retail titles outside APIs |
| `GDFX` | Game DVD / ISO | **255 chars** | Supports long filenames on optical discs |

Path conventions:

- Always use backslash (`\`) as the directory separator.
- Use only printable characters; avoid control characters `0-31` and reserved path characters.
- Common device roots in XDK docs:
  - `game:\` - Active title media directory (disc or launched folder).
  - `cache:\` (or `cache0:\`, `cache1:\`) - Temporary utility drive partition.
  - `hdd:\` - Hard drive (available on dev kits / RGH homebrew environments; restricted on retail).
  - `dvd:\` - Optical drive.
  - `devkit:\` - Dev-kit mapping (`DmMapDevkitDrive`).
  - `usb0:\` - Community/homebrew convention for attached USB storage (note: Spring 2010 retail update supports USB Mass Storage devices via `XContent` APIs, and Xbox 360 Slim replaced MU ports with internal flash IMUs).

### Utility Cache Drive APIs

- `XMountUtilityDrive(fFormatClean, dwBytesPerCluster, dwFileCacheSize)` mounts an unused **2 GB** partition as `cache:\` (only once per mount; 2 cache partitions exist on console).
  - `dwBytesPerCluster`: 4K, 8K, 16K, 32K, or 64K.
  - `dwFileCacheSize`: 20 KB minimum to 1020 KB maximum (allocated from title workspace heap; `0` selects 20 KB).
- `XMountUtilityDriveEx(dwFlags, ...)` supports `XMOUNTUTILITYDRIVE_FORMAT0` (`cache0:\` + `cache:\`), `XMOUNTUTILITYDRIVE_FORMAT1` (`cache1:\`), `XMOUNTUTILITYDRIVE_FORMAT_ALL`, or `0` to reconnect without formatting.

### Disc Formats: XGD2 vs XGD3

- **XGD3** (introduced 2011) expands usable disc capacity from **6.8 binary GB** to **7.8 binary GB** (precisely **+1,040,777,216 bytes**).
- Compatible with all Xbox 360 consoles; adds Content Integrity Verification (CIV) support for piracy/integrity checks.

### Master ID (`XeMID`) Format

Example: `XX211199A01X11_FFFFFFFF` (Xenon Master ID stamped on test/certification discs; `XX` = 2-character ASCII publisher code followed by title/region/disc/version identifiers).

## Essential XDK Utilities Reference

| Tool | Purpose |
| --- | --- |
| `cl.exe`, `link.exe`, `dumpbin.exe`, `editbin.exe` | MSVC 2010 Xbox 360 compiler, linker, and binary inspection |
| `imagexex.exe` | Convert PE `.exe` to `.xex` and embed/dump sections |
| `xbWatson` | Remote console debug text output viewer |
| `XBECopy` | Copy files between PC and dev-kit console |
| `xkd.exe`, `windbg.exe`, `i386kd.exe` | Xbox 360 kernel debugger and crash dump analysis |
| `xbMemDump` | Dump console memory for inspection |
| `APIMon` | Trap selected XTL APIs via `.xdb` symbols, count calls, force return values |
| `Debug Monitor` (`xbdm.lib`) | Remote console control (Native, COM, Managed APIs) |
| `Profile Manager` | Automate test gamer profiles |
| `XSim` (`xsimfiledumper.exe`) | Automated controller input recording/playback |
| `SubVal` / `GSubVal` (`subval.exe`) | Submission package validator (CLI and GUI) |
| `xbGameDisc.exe` | Game disc layout authoring |
| `gdf2content.exe` / `gdf2file` | Convert GDF disc images to content packages or loose files |
| `xexpdb` / `pdbinfo` | Extract PDB signature info from `.xex` or `.pdb` |
| `dlclicense` / `deeplinktester` | Test DLC licensing and deep-linking flows |
| `xbcompress.exe` | Compression utility |

## XDK Release Timeline Milestone Notes

- **Sept 2013 (`21256.17`):** Retired July 2012 XDK (certification allowed Nov 2012 or Sept 2013). Added local-currency Marketplace enumerators (`XMarketplaceCreateCurrencyOfferEnumerator`, `XMarketplaceCreateCurrencyOfferEnumeratorByOffering`) replacing Points enumerators.
- **Nov 2012:** Retired Dec 2011 XDK.
- **Feb 2010:** Upgraded compiler front-end to Visual C++ 2010 (partial C++0x).
- **Mar 2010:** Replaced `gc.exe` grammar compiler with `xbpg.exe`.
- **Spring 2010:** Added USB Mass Storage support (and Slim IMU).
- **Aug 2010:** Microsoft shifted official game configuration workflows from XLAST to GDN / Xbox LIVE Publishing Toolkit.
- **June 2009:** Retired mandatory video TCRs for 720p, 16:9, and AA (converted to recommendations).
- **Dec 2014 (`v3.4a`):** Last TCR update included inside `xbox360_tcrs.htm` of this archive.
