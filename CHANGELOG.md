# StemWise public source changelog

This file records **public repository history only**. It does not imply that the Android application, FLAC decoder, or full model pipeline was independently built, tested, or released.

## December 12, 2026: Arabic glyph comparison

- Compare contextual Arabic presentation forms and letter ligatures in published lyric sources without rewriting the displayed lyrics.
- Keep word boundaries and pronunciation marks significant. Phrase abbreviations are not expanded into multiple words.
- Cover monolingual and mixed-language inputs with model-free fixtures, including changed text and abbreviation rejection.

## December 2, 2026: paired word-boundary review

- Retain matching release alternatives and extend the listening range through the following word's independently supported entrance.
- Keep the following onset open for its own review even when the previous word's release has been cleared. Detecting the conflict does not automatically retime either word.
- Exercise the actual timing review, delivery check and generated WAV excerpt with model-free fixtures. See the [reproduction guide](public-bench/ENGINE-REGRESSIONS.md).

## November 25, 2026: Windows lyric-engine source update

- Added occurrence-specific recovery for sustained vowel releases, clipped words and displaced adjacent entrances.
- Added role-specific evidence for some repeated and overlapping lead/choir passages, and preview reporting for timed copies of known lead lines.
- Added a verified instrumental-break delivery guard and stale-analysis refresh for eligible pending native editorial jobs.
- Added model-free regression cases and a public CI job. See the [reproduction guide](public-bench/ENGINE-REGRESSIONS.md) for the coverage and limits.
- No private song inputs, model weights, delivery packages or campaign records are included.

## Unreleased — public-source preparation (November 20, 2026)

- Published a privacy-filtered source-only snapshot of the Android and Windows development project.
- Added an MIT license for first-party public code while retaining applicable upstream notices.
- Expanded architecture and feature documentation for real-time native multibus mixing, independently controlled stems, and FLAC-oriented workflows.
- Added a standalone real-C++-mixer synthetic demonstration and generated-output checks.
- Added an explicitly synthetic multilingual word-timing scoring contract with negative controls; **not** a singing-model benchmark.
- Added a narrowly scoped GitHub Actions smoke workflow; successful execution must be verified from actual run records.
- Documented clean-checkout build gaps, a roadmap, contribution instructions, and public issues.

## Release policy

There is **no qualified downloadable Android APK or independently validated full-system release** in this public repository. Any future release announcement must identify the source commit, exact commands, supported platform, build/test outcomes, checksums, third-party license compliance, and known limitations. Source-only previews should be labeled plainly and not represented as production releases.
