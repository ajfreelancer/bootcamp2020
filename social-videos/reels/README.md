# Animated reels (HyperFrames)

Vertical 1080x1920 videos from real job photos: British male voice (`bm_lewis`), moving captions, arrow labels, a different photo change for each job, WhatsApp end card. Everything used here is free for business use.

- `reels.json`: the words, photos, camera moves and arrow labels for each video. `*stars*` make a word gold.
- `template.html`: the look and the motion.
- `build.py`: makes one HyperFrames project per video (voice, music, sounds, photos, page).
- `roof-time-lapse/`: the four-stage slate roof video. `align.py` lines up the four photos first.

A shot is `[photo number, start view, end view, share of the line, arrow labels...]`. A view is `[x, y, zoom]`, from 0 to 1 across the photo. Add `f` to the photo number (`"6f"`) to show a whole landscape photo on a soft, dark copy of itself.

`move` sets the photo change: `courses` (roofs), `tiles`, `stripes`, `slats`, `slide`, `studs`.

## Make the videos

Needs `pip install kokoro-onnx soundfile opencv-python-headless`, `kokoro-v1.0.onnx` and `voices-v1.0.bin` (GitHub releases of thewh1teagle/kokoro-onnx, tag `model-files-v1.0`), and ffmpeg. Job photos come from arkivongroup.co.uk, named `<p>-<number>.jpg`. The shared folder holds `Montserrat.ttf`, `gsap.min.js` and the three files here (`logo.svg`, `package.json`, `hyperframes.json`).

    python build.py <photos> <models> <shared> <out>        # all
    python build.py <photos> <models> <shared> <out> 5      # only video 5
    cd <out>/5-slate-roof-details
    npx hyperframes check
    npx hyperframes render --output 5.mp4

Look at each arrow label before posting: it must point at the right part. The mp4 files are not stored here.
