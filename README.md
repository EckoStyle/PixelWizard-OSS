# PixelWizard

Local AI image upscaling for desktop users. PixelWizard wraps Real-ESRGAN in a Python/Tkinter interface with batch processing, 2x/4x/8x scaling and progress reporting, collision-safe PNG output and per-image error handling.

**Status:** early development; initial source-only release. No production readiness or benchmark claims are made.

## Setup

Use Python 3.11 in a virtual environment. Install PyTorch for your platform using https://pytorch.org/get-started/locally/ and then:

```sh
python -m pip install -r requirements.txt
python PixelWizard.py
```

On Linux, Tkinter may require the system package python3-tk. Choose images, a scale and a separate output directory. Model weights are downloaded on demand if absent. CPU inference is slower than CUDA and large images may require significant RAM. Only load trusted model weights.

## Tests

Run `python -m unittest test_output_paths` for the lightweight output filename regression tests. Full model inference has not yet been validated in a clean environment.

## Roadmap

- Verify clean installation and CPU/CUDA inference.
- Improve batch processing, cancellation and memory usage.
- Add regression tests and accessible interface controls.
- Publish reproducible releases and example images with clear usage rights.

## Credits and licensing

The inference implementation is based on [ai-forever/Real-ESRGAN](https://github.com/ai-forever/Real-ESRGAN), distributed under BSD-3-Clause. See the upstream license and model card. The original Real-ESRGAN research is credited to its authors. Original PixelWizard code is licensed under MIT (see LICENSE). The upstream BSD-3-Clause notice is preserved in RealESRGAN/LICENSE. See THIRD_PARTY_NOTICES.md. Model redistribution rights remain under review; this repository excludes bundled model weights and artwork.

Contributions and bug reports are welcome via GitHub issues and pull requests.
