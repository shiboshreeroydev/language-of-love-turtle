# 🌹 Language of Love — Python turtle

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)](#run)
[![Languages](https://img.shields.io/badge/languages-117-ff69b4)](#)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> *“Love has no language, yet every language knows how to express it.”*

<p align="center">
  <img src="images/facebook-poster.png" alt="Language of Love poster" width="420">
</p>

A rose made of “I love you” written 22,186 times in 117 languages,
rebuilt with Python's built-in **turtle** module only.
No pip installs, no extra libraries.

## Output

| Bud | Bloom | Petal close-up | Final rose |
|---|---|---|---|
| ![Bud](images/output-bud.png) | ![Bloom](images/output-bloom.png) | ![Petal close-up](images/output-closeup.png) | ![Final rose](images/output-final-rose.png) |

![Preview contact sheet](images/preview-contact-sheet.png)

## Run

```bash
python language_of_love_turtle.py
```

On Windows you can also double-click `run_windows.bat`.

## What happens (25 seconds)

1. Sentences streak in and form a pink rose **bud** with a green stem
   and leaves. The counter climbs to **22,186**.
2. The bud **blooms** open while the camera orbits above it.
3. The camera dives into the petals — giant phrases in many languages
   drift past — then pulls back through the **stem**.
4. The full bloomed rose rotates and the final **quote** fades in:
   *“Love has no language, yet every language knows how to express it.”*

The code-editor panel at the bottom scrolls through
`languageData.json` (all 117 languages) the whole time.

## Controls

| Key | Action |
|---|---|
| `SPACE` | pause / resume |
| `R` | restart |
| `←` / `→` | seek −1s / +1s |
| `F` | fullscreen on/off |
| `S` | save current frame as EPS image |
| `ESC` | quit |

## Options

```bash
python language_of_love_turtle.py --density 0.6   # fewer sentences, faster on slow PCs
python language_of_love_turtle.py --start-at 12   # start at the petal close-up
python language_of_love_turtle.py --scale 0.8     # smaller window
python language_of_love_turtle.py --self-test     # verify data + maths, no window
python language_of_love_turtle.py --render-frame 24 --output final.eps
```

## How it works

- 117 real translations are embedded in the file (`LANGUAGES`).
- ~1,320 visible sentences are placed on parametric 3D petal, centre,
  stem, leaf and sepal surfaces, then projected with an orbiting
  camera (azimuth / elevation / zoom keyframes).  The bud morphs
  into a stippled, wireframe-meshed rose dome as it blooms, with
  shaded petal bodies underneath so the flower reads as a real rose
  instead of a pink blob.
- Calling `turtle.write()` + `clear()` thousands of times per frame
  freezes Tk, so the moving sentences are persistent text items on
  turtle's own canvas (`screen.getcanvas()`), created once and only
  repositioned each frame. Colour/font updates are staggered across
  frames and text measuring is cached, which keeps playback at
  roughly 20 fps.
- Fonts are picked per script from whatever your OS already has
  (Georgia / Nirmala UI / Segoe UI on Windows, Noto on Linux), so
  Bengali, Arabic, Chinese, Korean and the rest render properly.


## Author

**Shiboshree Roy (Devil)** — Qodora Software Solution Service Ltd., Banani, Dhaka, Bangladesh
GitHub: [@shiboshreeroydev](https://github.com/shiboshreeroydev)

## License

[MIT](LICENSE)
