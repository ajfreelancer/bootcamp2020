# Voiced reels

`videos.json` holds the words and photos for each video. `make.py` builds them (1080x1920, voice, captions, music). The mp4 files are not stored here.

Needs: `pip install kokoro-onnx soundfile pillow opencv-python-headless`, `kokoro-v1.0.onnx` and `voices-v1.0.bin` (GitHub releases of thewh1teagle/kokoro-onnx, tag `model-files-v1.0`), the Montserrat variable font (google/fonts), and a photo folder with the project photos from arkivongroup.co.uk named `<p>-<number>.jpg` plus `logo.png`.

    python make.py all <photos> <models> <font.ttf> <outdir>          # videos
    python make.py 3 <photos> <models> <font.ttf> <outdir> --still    # quick preview of video 3

## Cinematic tips (`cinematic/`)

One niche per video, one useful tip, no job photos. The scenes are AI-made or 3D, so never present them as Arkivon jobs, and turn on the AI label when posting.

- `voice.py` makes a natural narration (use the male voice, `bm_lewis`) from `waterproof.json` and checks the words with speech recognition.
- `shower.py` renders 3D shots in Blender (`pip install bpy`). The film uses `layers`: tiles, adhesive, tanking, wall board, frame.
- The other clips are 5 second 9:16 image-to-video clips from Higgsfield: hero, macro, bath, damp, ceiling, brush, phone.
- `edit.py` cuts everything to the voice and adds captions, labels, sound, logo and end card.

Check building details in every AI picture. The first phone shot had the shower fitted before the tiles.

## Roofing tips (`roofing/`)

Six reels, one roof tip each. `lines.json` holds the words, `roof.json` the shots and hook text, `captions.md` the posts.

- `roof.py` turns still pictures into moving shots with a depth map (`depth_anything_v2_vits.onnx`, GitHub releases of fabio-sim/Depth-Anything-ONNX, v2.0.0), adds rain, ripples, dust, the gold ring and the slope diagram, and cuts to the voice from `cinematic/voice.py` (one `[[line, gap], ...]` file per video).
- `door`, `rubber` and `moss` also use 3 second Kling 3.0 clips.
- "Joins" and a sentence starting with "Moss" were misheard by the speech check, so the scripts say "joints" and "Have the moss scraped off".
