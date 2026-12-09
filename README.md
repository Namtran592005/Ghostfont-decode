# Ghostfont decode

[Tiếng Việt](README.vi.md)

This repository contains the original Ghost Font test video, motion-based decoding tools, and the recovered result: **HELLO HUMAN**.

## Original video

[Open or download the original Ghost Font video](ghostfont.mp4)

## Decoded result

The clearest reconstruction uses 7 frames spaced 2 source frames apart. The window starts at frame 132, around 4.41 seconds, and the text layer is aligned at +4.00 pixels per sample.

<table>
<tr>
<td align="center"><img src="text_median.png" width="420" alt="Recovered text: HELLO HUMAN"></td>
<td align="center"><img src="top_medians.png" width="420" alt="Top median reconstructions"></td>
</tr>
<tr>
<td align="center"><img src="mask.png" width="300" alt="Text motion mask"></td>
<td align="center"><img src="composite.png" width="300" alt="Recovered text composited on the reference frame"></td>
</tr>
</table>

The first row shows the clearest text reconstruction and the top median candidates. The second row shows the smaller motion mask and the composite result.

## Run the decoder

Install the dependencies:

```bash
pip install -r requirements.txt
```

Run the short-window recovery tool:

```bash
python short_window_recover.py ghostfont.mp4 \\
  --stride 2 --count 7 --out recovered
```

The tool aligns short frame windows at candidate velocities, uses temporal stability to isolate the smaller moving text layer, and reconstructs the text with a median stack.

## Files

- `ghostfont.mp4`: original Ghost Font video.
- `short_window_recover.py`: optimized decoder.
- `text_median.png`: clearest recovered image.
- `top_medians.png`: median reconstruction candidates.
- `mask.png`: text-layer motion mask.
- `composite.png`: recovered text over the reference frame.
- `analysis-findings.md`: analysis log.
- `README.vi.md`: Vietnamese README.
