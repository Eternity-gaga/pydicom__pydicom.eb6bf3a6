# Copyright 2008-2024 pydicom authors. See LICENSE file for details.
"""Interface for *Pixel Data* encoding, not intended to be used directly."""

from typing import cast

from pydicom.pixels.encoders.base import EncodeRunner
from pydicom.uid import RLELossless

try:
    import gdcm

    GDCM_VERSION = tuple(int(x) for x in gdcm.Version.GetVersion().split("."))
    HAVE_GDCM = True
except ImportError:
    HAVE_GDCM = False


ENCODER_DEPENDENCIES = {
    RLELossless: ("gdcm>=3.0.10",),
}


def is_available(uid: str) -> bool:
    """Return ``True`` if a pixel data encoder for `uid` is available for use,
    ``False`` otherwise.
    """
    if not HAVE_GDCM or GDCM_VERSION < (3, 0, 10):
        return False

    return uid in ENCODER_DEPENDENCIES


def encode_pixel_data(src: bytes, runner: EncodeRunner) -> bytes:
    """Return the encoded image data in `src`.

    Parameters
    ----------
    src : bytes
        The raw image frame data to be encoded.
    runner : pydicom.pixels.encoders.base.EncodeRunner
        The runner managing the encoding process.

    Returns
    -------
    bytes
        The encoded image data.
    """
    byteorder = runner.get_option("byteorder", "<")
    if byteorder == ">":
        raise ValueError("Unsupported option \"byteorder = '>'\"")

    return _ENCODERS[runner.transfer_syntax](src, runner)


def _rle_encode(src: bytes, runner: EncodeRunner) ->bytes:
    """Return RLE encoded image data from `src`.

    Parameters
    ----------
    src : bytes
        The raw image frame data to be encoded.
    runner : pydicom.pixels.encoders.base.EncodeRunner
        The runner managing the encoding process.

    Returns
    -------
    bytes
        The encoded image data.
    """
    writer = gdcm.ImageWriter()
    image = gdcm.Image()
    
    # Set image dimensions
    dims = runner.frame_shape
    image.SetDimensions((dims[0], dims[1], 1))
    
    # Set pixel format
    samples = runner.samples_per_pixel
    bits_allocated = runner.bits_allocated
    bits_stored = runner.bits_stored
    pixel_type = gdcm.PixelFormat.UINT8 if bits_allocated == 8 else gdcm.PixelFormat.UINT16
    image.SetPixelFormat(pixel_type)
    image.SetIntercept(0)
    image.SetSlope(1)
    image.SetNumberOfDimensions(2)
    image.SetPlanarConfiguration(runner.planar_configuration)
    image.SetPhotometricInterpretation(gdcm.PhotometricInterpretation.GetPIType(runner.photometric_interpretation))
    image.SetTransferSyntax(gdcm.TransferSyntax.RLELossless)
    
    # Create data element with source data
    elem = gdcm.DataElement(gdcm.Tag(0x7fe0, 0x0010))
    elem.SetByteStringValue(src)
    
    # Create image and write
    writer.SetImage(image)
    writer.SetFile(gdcm.File())
    writer.GetFile().GetDataSet().Insert(elem)
    
    # Get encoded bytes
    writer.Write()
    return writer.GetStream().get()


_ENCODERS = {RLELossless: _rle_encode}
