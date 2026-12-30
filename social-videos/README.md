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
