# Voiced reels

`videos.json` holds the words and photos for each video. `make.py` builds them (1080x1920, voice, captions, music). The mp4 files are not stored here.

Needs: `pip install kokoro-onnx soundfile pillow opencv-python-headless`, `kokoro-v1.0.onnx` and `voices-v1.0.bin` (GitHub releases of thewh1teagle/kokoro-onnx, tag `model-files-v1.0`), the Montserrat variable font (google/fonts), and a photo folder with the project photos from arkivongroup.co.uk named `<p>-<number>.jpg` plus `logo.png`.

    python make.py all <photos> <models> <font.ttf> <outdir>          # videos
    python make.py 3 <photos> <models> <font.ttf> <outdir> --still    # quick preview of video 3
