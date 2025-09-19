import base64
import io
import os
import uuid
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
from openai import AsyncOpenAI
from image_prompt import product_effects


class ImageProcessor:
    def __init__(self, api_key: str):
        self.client = AsyncOpenAI(api_key=api_key)
        self.storage_dir = "generated_images"
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir)

    async def process_image(self, uploaded_image_bytes: bytes, product_name: str):
        """Process uploaded image and generate before/after comparison"""
        try:
            # Convert uploaded image to PIL
            original_image = Image.open(io.BytesIO(uploaded_image_bytes))

            if product_name not in product_effects:
                raise ValueError(
                    f"Product '{product_name}' not found. Available: {list(product_effects.keys())}"
                )

            product_info = product_effects[product_name]

            # Generate AI-enhanced image
            enhanced_image = await self._generate_enhanced_image(
                original_image, product_name
            )

            # Create side-by-side comparison
            before_after_image, saved_path = self._create_before_after_comparison(
                original_image, enhanced_image, product_name
            )

            return {
                "success": True,
                "before_after_image": self._image_to_base64(before_after_image),
                "product_info": product_info,
                "base64_original": self._image_to_base64(original_image),
                "saved_path": saved_path,
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def _generate_enhanced_image(self, original_image: Image.Image, product_name: str) -> Image.Image:
        try:
            product = product_effects[product_name]
            product_prompt =(
                f"Natural skin improvement only. Keep all skin texture, pores, and natural details visible. "
                f"Apply these subtle changes: {' | '.join(product['effects'])}. "
                f"Result must look like an unedited photograph with natural skin imperfections."
            )



            # Convert PIL image to BytesIO (OpenAI expects file-like input)
            img_bytes = io.BytesIO()
            original_image.save(img_bytes, format="PNG")
            img_bytes.seek(0)

            # Call OpenAI edit endpoint with file upload
            response = await self.client.images.edit(
                model="gpt-image-1",
                image=[("hand.png", img_bytes)],  
                prompt=product_prompt,
                size="1024x1024",
                n=1
            )

            enhanced_image_data = base64.b64decode(response.data[0].b64_json)
            enhanced_image = Image.open(io.BytesIO(enhanced_image_data))

            return enhanced_image

        except Exception as e:
            print(f"Error generating enhanced image: {str(e)}")
            return original_image



    def _create_before_after_comparison(
        self, before_image: Image.Image, after_image: Image.Image, product_name: str
    ) -> tuple:
        """Create side-by-side comparison image"""
        try:
            target_w, target_h = 400, 500
            before_resized = before_image.resize(
                (target_w, target_h), Image.Resampling.LANCZOS
            )
            after_resized = after_image.resize(
                (target_w, target_h), Image.Resampling.LANCZOS
            )

            canvas_w = target_w * 2 + 20
            canvas_h = target_h + 100
            canvas = Image.new("RGB", (canvas_w, canvas_h), "white")

            canvas.paste(before_resized, (0, 50))
            canvas.paste(after_resized, (target_w + 20, 50))

            draw = ImageDraw.Draw(canvas)
            try:
                font_large = ImageFont.truetype("arial.ttf", 24)
                font_medium = ImageFont.truetype("arial.ttf", 16)
            except:
                font_large = ImageFont.load_default()
                font_medium = ImageFont.load_default()

            draw.text((target_w // 2 - 30, 10), "BEFORE", fill="black", font=font_large)
            draw.text(
                (target_w + 20 + target_w // 2 - 30, 10), "AFTER", fill="black", font=font_large
            )

            product_display_name = product_effects[product_name]["name"]
            draw.text(
                (10, canvas_h - 30),
                f"Product: {product_display_name}",
                fill="gray",
                font=font_medium,
            )

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            unique_id = str(uuid.uuid4())[:8]
            filename = f"before_after_{product_name}_{timestamp}_{unique_id}.png"
            filepath = os.path.join(self.storage_dir, filename)

            canvas.save(filepath, "PNG", quality=95)

            return canvas, filepath

        except Exception as e:
            raise Exception(f"Failed to create comparison: {str(e)}")

    def _image_to_base64(self, image: Image.Image) -> str:
        buf = io.BytesIO()
        image.save(buf, format="PNG")
        return base64.b64encode(buf.getvalue()).decode("utf-8")

    def get_available_products(self):
        return list(product_effects.keys())

    def get_saved_images(self):
        try:
            if not os.path.exists(self.storage_dir):
                return []
            images = []
            for filename in os.listdir(self.storage_dir):
                if filename.endswith((".png", ".jpg", ".jpeg")):
                    filepath = os.path.join(self.storage_dir, filename)
                    size = os.path.getsize(filepath)
                    ctime = os.path.getmtime(filepath)
                    images.append(
                        {
                            "filename": filename,
                            "filepath": filepath,
                            "size": size,
                            "created": datetime.fromtimestamp(ctime).strftime(
                                "%Y-%m-%d %H:%M:%S"
                            ),
                        }
                    )
            return sorted(images, key=lambda x: x["created"], reverse=True)
        except Exception as e:
            print(f"Error reading saved images: {str(e)}")
            return []
