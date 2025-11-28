# Copyright 2008-2024 pydicom authors. See LICENSE file for details.
"""Use pyjpegls <https://github.com/pydicom/pyjpegls> to compress *Pixel Data*.

This module is not intended to be used directly.
"""

from typing import cast

from pydicom import uid
from pydicom.pixels.encoders.base import EncodeRunner
from pydicom.pixels.utils import _passes_version_check

try:
    import jpeg_ls

except ImportError:
    pass


ENCODER_DEPENDENCIES = {
    uid.JPEGLSLossless: ("numpy", "pyjpegls>=1.3"),
    uid.JPEGLSNearLossless: ("numpy", "pyjpegls>=1.3"),
}


def is_available(uid: str) -> bool:
    """Return ``True`` if the decoder has its dependencies met, ``False`` otherwise"""
    return _passes_version_check("jpeg_ls", (1, 3))


def _encode_frame(src: bytes, runner: EncodeRunner) ->bytearray:
    """Return the image data in `src` as a JPEG-LS encoded codestream."""
    # Get encoding parameters from runner
    bits_allocated = runner.bits_allocated
    bits_stored = runner.bits_stored
    samples_per_pixel = runner.samples_per_pixel
    rows = runner.rows
    columns = runner.columns
    near_lossless = runner.get_option("near_lossless", 0)
    
    # Perform JPEG-LS encoding
    encoded = jpeg_ls.encode(
        src,
        rows=rows,
        columns=columns,
        bits_allocated=bits_allocated,
        bits_stored=bits_stored,
        samples_per_pixel=samples_per_pixel,
        near_lossless=near_lossless,
    )
    
    return bytearray(encoded)
