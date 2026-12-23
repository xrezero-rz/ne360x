# Contributing to NE360X

Thanks for helping keep Xbox 360 engineering knowledge accurate!

## What We Welcome
- Verified corrections or additions backed by **XDK 21256.17** headers/docs or real hardware tests.
- Clearly tagged `[Community]` notes for Aurora, DashLaunch, BadUpdate, `libxenon`, or `XenonRecomp`.
- New read-only rules for `skills/ne360x/scripts/x360_static_audit.py`.
- Clearer technical writing, examples, and formatting.

## Rules
1. **No proprietary content:** Never open PRs uploading Microsoft XDK installers, SDK headers, CHM files, keyvaults, or retail keys.
2. **Tag provenance:** Always state whether a claim is `[XDK 21256.17]`, `[TCR v3.4a]`, `[Community]`, or verified on hardware (specify console type: Retail / RGH / Standard XDK / XDK-GB).
3. **Run validation before submitting:**
   ```bash
   python3 skills/ne360x/scripts/validate_ne360x.py skills/ne360x
   ```
4. **Stay minimal:** Keep `skills/ne360x/SKILL.md` lean and put deep tables/details in the appropriate `references/*.md` file.
