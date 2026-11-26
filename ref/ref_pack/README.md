# Reference video pack (for Claude Code)

Claude Code cannot watch video, so the reference clip is unpacked here into images and data it can read.

Source: 29.0 s, 720x1280 (9:16), 30 fps, pixel-art "how it works" explainer with chiptune music.

## Files
- `sheets/` - 3 contact sheets, 20 frames each, one frame every 0.5 s, timestamp printed above each frame. **Read these first.**
- `frames/t_XX.Xs.jpg` - the same frames individually at 360x640, for a closer look at any moment.
- `camera_motion.csv` - measured camera motion every 0.1 s (optical flow, similarity fit): zoom factor, pan in px (at 720 px width), and mean frame difference.
- `audio_spectrogram.png` - spectrogram of the soundtrack (log frequency). `audio.mp3` - the soundtrack itself.
- `reference_small.mp4` - small re-encode (360x640) of the full clip, for a human to play.

## What to analyse
1. Camera: where it holds, where it zooms slowly, where it punches in, and how it moves between views (no hard cuts were detected).
2. Transitions: how one view replaces another (slide / push vs. zoom-through).
3. Labels: position, two-line colour scheme, typewriter reveal, callout line and marker.
4. Pacing: how long each label stays, how many per section.
5. Ending: zoom back out to the opening shot, big title, dimmed end card.

## Camera motion summary (per 0.5 s)
zoom > 1 = zooming in, < 1 = zooming out. Pan in px at 720 px width. High frame_diff with zoom near 1 usually means a slide/push transition or in-scene animation.

| t (s) | zoom / 0.5 s | pan x | pan y | frame diff |
|---|---|---|---|---|
|  0.1 | x1.00 | -0 | -0 | 4.9 |
|  0.6 | x1.05 | -13 | -29 | 3.2 |
|  1.1 | x1.11 | -28 | -72 | 4.9 |
|  1.6 | x1.12 | -31 | -80 | 4.9 |
|  2.1 | x1.49 | -101 | -297 | 12.6 |
|  2.6 | x1.46 | -567 | +323 | 13.3 |
|  3.1 | x1.71 | -213 | -391 | 12.4 |
|  3.6 | x0.91 | +40 | -107 | 28.2 |
|  4.1 | x1.02 | -6 | -24 | 12.5 |
|  4.6 | x1.07 | -15 | -40 | 14.4 |
|  5.1 | x1.06 | -8 | -35 | 15.2 |
|  5.6 | x1.06 | -11 | -24 | 16.7 |
|  6.1 | x1.04 | +6 | -23 | 15.3 |
|  6.6 | x1.01 | +17 | +3 | 15.4 |
|  7.1 | x1.02 | -1 | -2 | 12.6 |
|  7.6 | x1.02 | -8 | -9 | 12.1 |
|  8.1 | x1.01 | -2 | -13 | 10.3 |
|  8.6 | x0.98 | +20 | -7 | 7.8 |
|  9.1 | x0.97 | +29 | -11 | 16.1 |
|  9.6 | x0.95 | +36 | -8 | 17.5 |
| 10.1 | x0.94 | +43 | -5 | 18.1 |
| 10.6 | x0.95 | +33 | -0 | 14.9 |
| 11.1 | x0.97 | +26 | -1 | 11.6 |
| 11.6 | x1.00 | +21 | -10 | 9.9 |
| 12.1 | x1.02 | +14 | -7 | 14.9 |
| 12.6 | x1.04 | +6 | -17 | 16.2 |
| 13.1 | x1.06 | +19 | -12 | 18.8 |
| 13.6 | x1.10 | +9 | -14 | 19.1 |
| 14.1 | x1.57 | -86 | -241 | 24.2 |
| 14.6 | x1.01 | -10 | -6 | 8.5 |
| 15.1 | x1.00 | -12 | -2 | 6.8 |
| 15.6 | x1.00 | -6 | -2 | 7.7 |
| 16.1 | x0.99 | -321 | +5 | 21.3 |
| 16.6 | x0.97 | -43 | +21 | 10.9 |
| 17.1 | x0.96 | +2 | +34 | 9.2 |
| 17.6 | x0.95 | +13 | +37 | 8.9 |
| 18.1 | x0.84 | +178 | +102 | 18.8 |
| 18.6 | x0.79 | +123 | +115 | 18.0 |
| 19.1 | x0.86 | +65 | +49 | 16.1 |
| 19.6 | x0.93 | +32 | +10 | 16.9 |
| 20.1 | x0.93 | +46 | -10 | 18.3 |
| 20.6 | x0.94 | +37 | -16 | 19.5 |
| 21.1 | x0.98 | +14 | -14 | 13.5 |
| 21.6 | x0.99 | +6 | -7 | 6.7 |
| 22.1 | x0.97 | +52 | +503 | 31.8 |
| 22.6 | x1.00 | -0 | +203 | 7.0 |
| 23.1 | x0.76 | +92 | +158 | 11.2 |
| 23.6 | x0.74 | +39 | +186 | 12.0 |
| 24.1 | x0.88 | +34 | +84 | 4.1 |
| 24.6 | x1.00 | -0 | +1 | 27.3 |
| 25.1 | x0.89 | +30 | +63 | 1.0 |
| 25.6 | x1.00 | +0 | +0 | 0.1 |
| 26.1 | x1.00 | +0 | +0 | 0.0 |
| 26.6 | x1.00 | +0 | +0 | 0.0 |
| 27.1 | x1.00 | -0 | -0 | 0.0 |
| 27.6 | x1.00 | -0 | -1 | 0.1 |
| 28.1 | x1.00 | -0 | -0 | 0.0 |
| 28.6 | x1.00 | +0 | +0 | 0.0 |