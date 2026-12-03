# Changelog

## 4.2.0-rc.1
- Local chart pulse on audio-snapped candle times, text remains stable. Original soundtrack remains default.
- 360x640 12fps 55s 660-frame render and complete decode passed. Full-resolution visual approval pending.

## 4.1.0-rc.3 — 2026-11-30
- User selects original upstream Skill BGM. Default studio and batch routing uses real audio music-first analysis, no synthetic fallback. Default 55s excerpt starts at 37.4s, mapping original 66.4s climax to 29s. Explicit alternate audio still supported.
- Original reference soundtrack is not bundled. Its redistribution and publication rights must be verified independently.

## 4.1.0-rc.2 — 2026-11-30
- Two original rhythm-game-inspired electronic music candidates: arcade 144 BPM and rush 160 BPM. Full rhythm from opening, syncopated bass, melodic motif, offbeat chords, arpeggios, layered drum kit, sidechain ducking. No external samples.
- Both 55s AAC stereo decodes passed. Peak after AAC -0.6/-0.8 dBFS; detected 278/302 onsets, both event alignment plans passed. Arcade 540x960/15fps/55s (825 frames) review render decoded without errors. Subjective music approval pending; no full-resolution RC2 delivery yet. V4.2 remains blocked.

## 4.1.0-rc.1 — 2026-11-30
- Music-first real-audio transient analysis, bounded event alignment, separate stamp accents and audit report. External music must cover the entire clip; no silent padding.
- Optional 55-second original sampled GM orchestral arrangement. Requires local FluidSynth + appropriately licensed SF2; no samples bundled. Tested using TimGM6mb (GPL-2 package; confirm asset usage rights before publication).
- Fixed NumPy JSON serialization issue, retested both original score (240 detected transients) and uploaded reference audio (304; internal analysis only, rights not verified). Final video H.264 1080x1920 30fps 1650 frames, AAC stereo, 55s 9168736 bytes, decoded without error. Peak before AAC -1.94 dBFS, RMS -16.85 dBFS. Subjective music approval, actual professional downloaded track and Lyria live call still pending. Do not promote beyond release candidate until approval. Existing V4.0 entry remains available.

## 4.0.0 — 2026-11-30
- Procedural parallax cutaways (village, gate, lake, palace); configurable event mapping. Foreground/midground/background have distinct motion and zoom. Historical scenery is illustrative.
- Batch entrypoint migrated to studio.py. Fixed rounded ROI dimensions after 180p batch test failed, retested successfully.
- Full 55s 1080x1920 / 30fps, 1650 video frames, AAC stereo, 9,164,488 bytes; complete decode successful. 25 sampled frames. No full subjective screening or platform retention test.

## 3.4.0 — 2026-11-30
- Four selectable visual systems: paper, ink, blackgold, terminal; red-up/green-down preserved. Shared layout, distinct palettes and labels.
- Four full-duration preview renders decoded; compared keyframes across themes.

## 3.3.0 — 2026-11-30
- Original stereo melodic score, harmony, bass, strings/brass synth layers, percussion and event-specific hits. 0.25s score grid, climax anticipation gap and aligned seal accents.
- 55s preview decoded; AAC stereo, mean -15.3 dBFS, peak -0.9 dBFS. Synthesized score, not a licensed commercial or generative orchestral recording.

## 3.2.0 — 2026-11-30
- Three hook types, automatic selection, low/high event-derived titles; original melodic score. All three preview variants decoded.

## 3.1.0 — 2026-11-30
- 短视频硬限制45–59秒，默认55秒，8–12个事件。
- 0秒首帧钩子，0.85秒反差转场，3秒进入人物事件。
- 55秒朱元璋示例；29–33秒登基高潮，51–55秒全局回顾。
- 缩短镜头缓动、加快印章触发；程序化鼓点与开头重音。
- 完整视频渲染/解码测试通过；未实测传播数据或多人物批量渲染。

## 3.0.0 — 2026-11-30
- 116.1秒电影运镜基线，动态K线、事件印章、可选音乐瞬态吸附、批量渲染。
