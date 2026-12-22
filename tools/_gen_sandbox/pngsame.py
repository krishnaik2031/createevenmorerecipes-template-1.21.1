"""Do two PNG byte strings hold the same picture? Used by check_generated.py and its sandbox (sitecustomize.py).

Encoders differ between machines (Pillow and zlib versions), so a generator rerun may write other bytes for the same image.
"""

import io


def _decode(data):
    from PIL import Image  # here, not at the top: every sandboxed generator loads this module at start-up

    with Image.open(io.BytesIO(data), formats=["PNG"]) as im:
        if getattr(im, "n_frames", 1) != 1:
            return None
        if im.mode.startswith(("I", "F")):  # 16 bit and more: converting to RGBA would clip
            return im.mode, im.size, im.tobytes()
        return "RGBA", im.size, im.convert("RGBA").tobytes()


def same_png(path, old, new):
    """True only when `path` is a .png and both byte strings decode to the same size and pixels."""
    if not str(path).lower().endswith(".png"):
        return False
    try:
        a = _decode(old)
        return a is not None and a == _decode(new)
    except Exception:  # no Pillow, or not a readable PNG: the bytes decide
        return False
