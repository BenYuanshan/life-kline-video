# V4.1 RC2 · Rhythm Motion
Goal: compelling rhythm-game-like instrumental music and satisfying synchronized visual feedback, not slow cinematic ambience. Candidate review only.
```bash
python rhythm_score.py --style arcade --out arcade.wav
python rhythm_score.py --style rush --out rush.wav
python music_first.py --config examples/zhuyuanzhang.json --audio arcade.wav --out preview.mp4 --report cues.json --size 540 --fps 15
```
Both pieces are deterministic original local synthesis. Arcade is 144 BPM; rush is 160 BPM, same melodic theme with denser countervoice. No third-party recordings. Neither is claimed to be professionally mastered or a proven retention improvement. Test: 55s each, 44.1kHz stereo, 278 and 302 detected transients, peak AAC -0.6 and -0.8 dBFS; arcade review render 825 frames and decoded cleanly. Final intended delivery still 1080x1920 30fps. Review music with user before advancing. Future V4.2 design: use explicit beat/bar/subdivision cues and action feedback (candle snap, small scale pulse, title entry, camera accents); do not flash the entire frame on each beat or sacrifice readability.
