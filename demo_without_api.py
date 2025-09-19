#!/usr/bin/env python3
"""
Demo script for the beauty product before/after image generation system
This version works without OpenAI API key to demonstrate the image processing
"""

import os
import io
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from image_prompt import product_effects

def create_test_image():
    """Create a simple test image for testing purposes"""
    # Create a simple test image with some "skin-like" colors
    img = Image.new('RGB', (400, 500), color='#F5D5B8')  # Light skin tone
    draw = ImageDraw.Draw(img)
    
    # Add some "blemishes" or spots to simulate real skin
    draw.ellipse([100, 150, 120, 170], fill='#D4A574')  # Dark spot
    draw.ellipse([200, 200, 210, 210], fill='#C49A6C')  # Small spot
    draw.ellipse([300, 180, 320, 200], fill='#B8905F')  # Another spot
    
    # Add some "wrinkles" (lines)
    draw.line([(150, 100), (180, 120)], fill='#D4A574', width=2)
    draw.line([(250, 150), (280, 170)], fill='#C49A6C', width=1)
    
    return img

def apply_sun_protection_effects(image: Image.Image) -> Image.Image:
    """Apply sun protection and glow effects"""
    # Slight warm tone enhancement (subtle tanning effect)
    enhancer = ImageEnhance.Color(image)
    image = enhancer.enhance(1.05)  # 5% warmer tone
    
    # Reduce blemishes and spots (slight blur and contrast adjustment)
    image = image.filter(ImageFilter.GaussianBlur(radius=0.5))
    
    # Enhance brightness slightly for glow effect
    enhancer = ImageEnhance.Brightness(image)
    image = enhancer.enhance(1.08)
    
    # Improve contrast for better skin texture
    enhancer = ImageEnhance.Contrast(image)
    image = enhancer.enhance(1.1)
    
    # Add subtle sharpening to maintain detail
    image = image.filter(ImageFilter.UnsharpMask(radius=1, percent=120, threshold=3))
    
    return image

def apply_brightening_effects(image: Image.Image) -> Image.Image:
    """Apply brightening and even tone effects"""
    # Increase brightness significantly
    enhancer = ImageEnhance.Brightness(image)
    image = enhancer.enhance(1.15)  # 15% brighter
    
    # Reduce contrast to even out skin tone
    enhancer = ImageEnhance.Contrast(image)
    image = enhancer.enhance(0.9)
    
    # Apply slight blur to reduce spots and blemishes
    image = image.filter(ImageFilter.GaussianBlur(radius=0.8))
    
    # Enhance color saturation for luminosity
    enhancer = ImageEnhance.Color(image)
    image = enhancer.enhance(1.1)
    
    # Add sharpening to maintain facial features
    image = image.filter(ImageFilter.UnsharpMask(radius=1.5, percent=110, threshold=2))
    
    return image

def apply_anti_aging_effects(image: Image.Image) -> Image.Image:
    """Apply anti-aging and firming effects"""
    # Slight brightness increase for youthful glow
    enhancer = ImageEnhance.Brightness(image)
    image = enhancer.enhance(1.1)
    
    # Enhance contrast for firmer appearance
    enhancer = ImageEnhance.Contrast(image)
    image = enhancer.enhance(1.15)
    
    # Apply moderate blur to reduce fine lines
    image = image.filter(ImageFilter.GaussianBlur(radius=0.6))
    
    # Enhance color for healthy appearance
    enhancer = ImageEnhance.Color(image)
    image = enhancer.enhance(1.08)
    
    # Apply sharpening to maintain structure while reducing wrinkles
    image = image.filter(ImageFilter.UnsharpMask(radius=1.2, percent=125, threshold=2))
    
    return image

def create_before_after_comparison(before_image: Image.Image, after_image: Image.Image, product_name: str) -> Image.Image:
    """Create a professional before/after comparison image"""
    # Resize images to standard size for comparison
    target_width = 400
    target_height = 500
    
    before_resized = before_image.resize((target_width, target_height), Image.Resampling.LANCZOS)
    after_resized = after_image.resize((target_width, target_height), Image.Resampling.LANCZOS)
    
    # Create comparison canvas
    canvas_width = target_width * 2 + 20  # 20px gap between images
    canvas_height = target_height + 100   # Extra space for labels
    canvas = Image.new('RGB', (canvas_width, canvas_height), 'white')
    
    # Paste images side by side
    canvas.paste(before_resized, (0, 50))
    canvas.paste(after_resized, (target_width + 20, 50))
    
    # Add labels
    draw = ImageDraw.Draw(canvas)
    
    # Try to use a better font, fallback to default if not available
    try:
        font_large = ImageFont.truetype("arial.ttf", 24)
        font_medium = ImageFont.truetype("arial.ttf", 16)
    except:
        font_large = ImageFont.load_default()
        font_medium = ImageFont.load_default()
    
    # Draw labels
    draw.text((target_width//2 - 30, 10), "BEFORE", fill='black', font=font_large)
    draw.text((target_width + 20 + target_width//2 - 30, 10), "AFTER", fill='black', font=font_large)
    
    # Add product name at bottom
    product_display_name = product_effects[product_name]["name"]
    draw.text((10, canvas_height - 30), f"Product: {product_display_name}", fill='gray', font=font_medium)
    
    return canvas

def demo_image_processing():
    """Demo the image processing functionality"""
    print("🎨 Beauty Product Before/After Demo")
    print("=" * 50)
    
    # Create test image
    test_image = create_test_image()
    print("✅ Test image created")
    
    # Create output directory
    output_dir = "demo_output"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Test each product
    products = ["PeptiPROTECT", "PeptiLIGHTEN", "PeptiLIFT"]
    enhancement_functions = {
        "PeptiPROTECT": apply_sun_protection_effects,
        "PeptiLIGHTEN": apply_brightening_effects,
        "PeptiLIFT": apply_anti_aging_effects
    }
    
    for product in products:
        print(f"\n🔬 Processing {product}...")
        
        # Apply enhancements
        enhanced_image = enhancement_functions[product](test_image.copy())
        
        # Create before/after comparison
        comparison = create_before_after_comparison(test_image, enhanced_image, product)
        
        # Save the result
        output_path = os.path.join(output_dir, f"{product}_demo.png")
        comparison.save(output_path, 'PNG', quality=95)
        
        print(f"✅ {product} demo saved to: {output_path}")
        print(f"   - Effects: {len(product_effects[product]['effects'])} enhancements applied")
    
    print(f"\n🎉 Demo completed successfully!")
    print(f"📁 Check the '{output_dir}' folder for results")
    print("\n📋 System Features Demonstrated:")
    print("   ✅ Realistic skin enhancement algorithms")
    print("   ✅ Professional before/after comparison")
    print("   ✅ Multiple product effects (3 products)")
    print("   ✅ Image processing without external APIs")
    print("   ✅ Automatic image saving")

def main():
    """Main demo function"""
    print("🚀 Starting Beauty Product Before/After Demo")
    
    try:
        demo_image_processing()
        print("\n✨ Demo completed! The system is working correctly.")
        print("💡 To use with real images, set up your OpenAI API key and run 'python main.py'")
    except Exception as e:
        print(f"❌ Demo failed with error: {str(e)}")

if __name__ == "__main__":
    main()
