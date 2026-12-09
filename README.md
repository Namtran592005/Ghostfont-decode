# Ghostfont decode

[Tiếng Việt](README.vi.md)

This repository contains the original Ghost Font test video, motion-based decoding tools, and the recovered result: **HELLO HUMAN**.

## Original video

<video controls width="720">
  <source src="ghostfont.mp4" type="video/mp4">
  Your browser does not support embedded video. [Download the original video](ghostfont.mp4).
</video>

[Open or download the original video](ghostfont.mp4)

## Decoded result

The clearest reconstruction uses 7 frames spaced 2 source frames apart. The window starts at frame 132, around 4.41 seconds, and the text layer is aligned at +4.00 pixels per sample.

![Recovered text: HELLO HUMAN](text_median.png)

The mask and composite used for the reconstruction are also available:

![Text motion mask](mask.png)

![Recovered text composited on the reference frame](composite.png)

## Run the decoder

Install the dependencies:

```bash
pip install -r requirements.txt
```

Run the short-window recovery tool:

```bash
python short_window_recover.py ghostfont.mp4 \
  --stride 2 --count 7 --out recovered
```

The tool aligns short frame windows at candidate velocities, uses temporal stability to isolate the smaller moving text layer, and reconstructs the text with a median stack.

## Files

- `ghostfont.mp4`: original Ghost Font video.
- `short_window_recover.py`: optimized decoder.
- `text_median.png`: clearest recovered image.
- `mask.png`: text-layer motion mask.
- `composite.png`: recovered text over the reference frame.
- `analysis-findings.md`: analysis log.
- `README.vi.md`: Vietnamese README.
