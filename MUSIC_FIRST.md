# V4.1 · Music-first release candidate

## Run
- Optional original sample-based score: `python orchestral.py --sf2 /path/to/licensed.sf2 --out score.wav` (FluidSynth shared library, local GM SF2 required).
- Analyze/mix/render: `python music_first.py --config examples/zhuyuanzhang.json --audio score.wav --out output.mp4 --report cue_report.json`.
- For approved longer tracks choose a continuous 55s excerpt with `--offset SECONDS`. Use `--plan-only` for validation without rendering. Do not pass short files and pad with silence.
- `studio.py` remains the V4.0-compatible entrypoint; music_first.py is the explicit candidate path.
- Lyria and other external music generation integrations are not included in this standalone repository.

## Cleared external candidates
- Scott Buckley, Vanguard: https://www.scottbuckley.com.au/library/vanguard/
- Scott Buckley, Legionnaire (2022 Remaster): https://www.scottbuckley.com.au/library/legionnaire-2022/
Both official pages state CC BY 4.0 including commercial projects, with attribution. Add title, author, source, license link and excerpt/edit indication. No MP3 downloaded in this environment; no Lyria key or CLI. These are recommended candidates, not used in the delivered sample.
- Local sample arrangement tested on TimGM6mb; Debian package copyright identifies GPL-2 and notes mixed public-domain/GPL samples. No soundfont, raw sample, or reference audio is distributed in Git. Confirm the terms for any rendered output before publication.

## Verification
Syntax checked; JSON serialization initially failed on numpy float32, fixed and repeated both analyses. Original: 240 detected transients; reference audio: 304 (analysis only, rights unknown). Original mix peak -1.94dBFS, RMS -16.85dBFS. Full render H264/AAC stereo 55.000s, 1080x1920 30fps 1650 frames, 9168736 bytes, full decode passed. Detected transients are not a validated beat/downbeat grid; auto music selection/true musical climax recognition and subjective listening not yet validated. Candidate only; retain stable 4.0.0. No automatic approval or next-version promotion.
