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

- `roof.py` turns still pictures into moving shots with a depth map (`depth_anything_v2_vits.onnx`, GitHub releases of fabio-sim/Depth-Anything-ONNX, v2.0.0) and cuts them to the voice from `cinematic/voice.py` (one `[[line, gap], ...]` file per video). Effects: rain, ripples, gold ring, growing damp patch, phone camera view, written quote card, closing door, labels.
- `roof3d.py` renders four 3D cutaways in Blender: `leak` (rain through a gap, along the rafter), `jet` (water driven under tiles), `edge` (rubber at the edge and up the wall), `fall` (why a flat roof slopes). Frames go in `<pictures>/3d/<shot>/`.
- `door`, `rubber` and `moss` also use 3 second Kling 3.0 clips.
- Every picture must show what the voice is saying at that moment. No filler shots.
- No "made with AI" text on the video (Omar's choice). Turn on the platform's AI label when posting.
- "Joins" and a sentence starting with "Moss" were misheard by the speech check, so the scripts say "joints" and "Have the moss scraped off".

## Strong motion (`motion/`)

The camera flies inside real photos, and the rooms break up and rebuild. Two reels: `walls` (behind the walls of a new home) and `stripes` (the Notting Hill shower).

- `prep.py` enlarges the photos and measures depth (`depth_anything_v2_vitb_indoor_dynamic.onnx`, same releases as above). `motion.py` draws in OpenGL without a graphics card: `pip install moderngl scipy`, `apt-get install libegl1 libegl-mesa0 libgl1-mesa-dri`.
- `reels.py` holds the shots: camera moves, breaks (`explode`, `flip`, `planks`), x-ray circle, flash prints and labels, all tied to words in the voice. `PAIRS` lines up a before photo with its after photo.
- Preview with `--at 1.2,3.4`. Render with `--part 0/4` to `3/4` together, then `--join 4`. `--sound` puts new sound on a finished video. Check the words in the final mix, not only in the voice file: effects once covered "cistern".
- Depth is smoothed on purpose (`SOFT`). Without it, studs and spindles get jagged edges when the camera moves. Raise it if long straight lines bend.
- Client and developer names on the floor or on boards are cleaned off the photos before use.
