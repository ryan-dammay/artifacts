# 53M · One Winning Team

A 16-second 4K motion piece that loops seamlessly: a gold spotlight with falling glitter, giant overlapping "53M" numerals drawn in thin
gold-foil outlines, and "ONE / WINNING / TEAM" set inside the 3's upper curve.

Page: https://ryan-dammay.github.io/artifacts/one-winning-team-53m/

## Files

- `53m-one-winning-team-3840x2160.mp4` – the video: 3840×2160, 30 fps, H.264, 16 s, no audio. The last frame matches the first, so it can loop indefinitely on any player set to repeat.
- `endframe-3840x2160.png` – a held frame at full size (taken at 12.9 s, before the fade-out).
- `poster.jpg` – a 1920px poster frame for the page.
- `index.html` – a page that plays the video, with download links.
- `source/scene.py`, `source/render.py` – the renderer (Python, skia-python, numpy, scipy, ffmpeg).
  Run `python3 source/render.py` to rebuild the MP4.

## Timeline

| Time | What happens |
| --- | --- |
| 0–2 s | Spotlight flickers on; gold dust falls through the beam and settles on the floor |
| 2–5 s | The 5, 3 and M outlines draw in, each led by a glowing point |
| 4.5–6 s | The dark numeral shapes fade in; a shine sweeps across the gold outlines |
| 6–8 s | "ONE WINNING TEAM" rises in letter by letter |
| 8–13 s | Hold with falling particles and a second shine at about 11 s; slow 4% push-in throughout |
| 13.3–14.7 s | Numerals and headline fade out |
| 14.3–16 s | The spotlight dims to black, matching the first frame so the loop restarts without a cut |

Fonts: Poppins Medium for both the numerals and the headline.
