# autoyt-render-worker

The Vast.ai serverless entry point of the autoyt.ai cloud render. Vast's start-server script clones this repository on each
worker and runs `python -m worker`.

`worker.py` only connects Vast's router to the render server that the worker image (`ghcr.io/rubenastals/autoyt-render`)
starts on `127.0.0.1:18000`. There is no render code and there are no keys here: this repository has to be public because Vast
clones it without credentials.
