import base64
from io import BytesIO
from PIL import Image

def _to_png_bytesio(img: Image.Image) -> BytesIO:
    out = BytesIO()
    img.save(out, format="PNG")
    out.seek(0)
    out.name = "image.png"
    return out

def image_base64_generation(image):
    img = Image.open(BytesIO(image))
    png_io = _to_png_bytesio(img)

    hashed_image = base64.b64encode(png_io.getvalue()).decode("utf-8")
    return hashed_image