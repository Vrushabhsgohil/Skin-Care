from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
import os
from dotenv import load_dotenv 
from image_process import ImageProcessor
import json

app = FastAPI()

load_dotenv()
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

# Initialize image processor
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY environment variable is required")

image_processor = ImageProcessor(OPENAI_API_KEY)

@app.get("/", response_class=HTMLResponse)
async def get_upload_page():
    """Serve the main upload page"""
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Beauty Product Before/After Generator</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                max-width: 800px;
                margin: 0 auto;
                padding: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
            }
            .container {
                background: white;
                padding: 30px;
                border-radius: 15px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            }
            h1 {
                text-align: center;
                color: #333;
                margin-bottom: 30px;
            }
            .form-group {
                margin-bottom: 20px;
            }
            label {
                display: block;
                margin-bottom: 8px;
                font-weight: bold;
                color: #555;
            }
            input[type="file"], select {
                width: 100%;
                padding: 12px;
                border: 2px solid #ddd;
                border-radius: 8px;
                font-size: 16px;
                box-sizing: border-box;
            }
            input[type="file"]:focus, select:focus {
                outline: none;
                border-color: #667eea;
            }
            button {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 15px 30px;
                border: none;
                border-radius: 8px;
                font-size: 16px;
                cursor: pointer;
                width: 100%;
                transition: transform 0.2s;
            }
            button:hover {
                transform: translateY(-2px);
            }
            button:disabled {
                opacity: 0.6;
                cursor: not-allowed;
                transform: none;
            }
            .loading {
                text-align: center;
                margin: 20px 0;
                color: #666;
            }
            .result {
                margin-top: 30px;
                text-align: center;
            }
            .result img {
                max-width: 100%;
                border-radius: 10px;
                box-shadow: 0 5px 15px rgba(0,0,0,0.2);
            }
            .comparison-container {
                display: flex;
                justify-content: center;
                margin: 20px 0;
            }
            .comparison-image {
                max-width: 90%;
                height: auto;
                border-radius: 15px;
                box-shadow: 0 8px 25px rgba(0,0,0,0.3);
            }
            .upload-preview {
                max-width: 200px;
                max-height: 200px;
                border-radius: 10px;
                margin: 10px 0;
                box-shadow: 0 3px 10px rgba(0,0,0,0.2);
            }
            .error {
                background: #ffebee;
                color: #c62828;
                padding: 15px;
                border-radius: 8px;
                margin: 20px 0;
            }
            .product-info {
                background: #f5f5f5;
                padding: 20px;
                border-radius: 8px;
                margin: 20px 0;
            }
            .product-info h3 {
                color: #333;
                margin-top: 0;
            }
            .effects-list {
                list-style-type: none;
                padding: 0;
            }
            .effects-list li {
                padding: 5px 0;
                border-bottom: 1px solid #eee;
            }
            .effects-list li:before {
                content: "✨ ";
                margin-right: 8px;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>✨ Beauty Product Before/After Generator</h1>
            
            <form id="uploadForm" enctype="multipart/form-data">
                <div class="form-group">
                    <label for="image">Upload Your Photo:</label>
                    <input type="file" id="image" name="image" accept="image/*" required>
                    <div id="imagePreview" style="display: none;">
                        <p>Preview:</p>
                        <img id="previewImg" class="upload-preview" alt="Preview">
                    </div>
                </div>
                
                <div class="form-group">
                    <label for="product">Select Product:</label>
                    <select id="product" name="product" required>
                        <option value="">Choose a product...</option>
                        <option value="PeptiPROTECT">PeptiPROTECT - Sun Protection & Glow</option>
                        <option value="PeptiLIGHTEN">PeptiLIGHTEN - Brightening & Even Tone</option>
                        <option value="PeptiLIFT">PeptiLIFT - Anti-Aging & Firming</option>
                    </select>
                </div>
                
                <button type="submit" id="submitBtn">Generate Before/After Image</button>
            </form>
            
            <div id="loading" class="loading" style="display: none;">
                <p>🔄 Generating your before/after image... This may take a moment.</p>
            </div>
            
            <div id="result" class="result" style="display: none;"></div>
        </div>

        <script>
            // Image preview functionality
            document.getElementById('image').addEventListener('change', function(e) {
                const file = e.target.files[0];
                if (file) {
                    const reader = new FileReader();
                    reader.onload = function(e) {
                        const preview = document.getElementById('imagePreview');
                        const previewImg = document.getElementById('previewImg');
                        previewImg.src = e.target.result;
                        preview.style.display = 'block';
                    };
                    reader.readAsDataURL(file);
                } else {
                    document.getElementById('imagePreview').style.display = 'none';
                }
            });

            document.getElementById('uploadForm').addEventListener('submit', async function(e) {
                e.preventDefault();
                
                const formData = new FormData();
                const imageFile = document.getElementById('image').files[0];
                const product = document.getElementById('product').value;
                
                if (!imageFile || !product) {
                    alert('Please select both an image and a product.');
                    return;
                }
                
                formData.append('image', imageFile);
                formData.append('product', product);
                
                // Show loading
                document.getElementById('loading').style.display = 'block';
                document.getElementById('result').style.display = 'none';
                document.getElementById('submitBtn').disabled = true;
                
                try {
                    const response = await fetch('/process-image', {
                        method: 'POST',
                        body: formData
                    });
                    
                    const result = await response.json();
                    
                    if (result.success) {
                        // Display result
                        const resultDiv = document.getElementById('result');
                        resultDiv.innerHTML = `
                            <h2>✨ Your Before/After Result</h2>
                            <div class="comparison-container">
                                <img src="data:image/png;base64,${result.before_after_image}" alt="Before/After Comparison" class="comparison-image">
                            </div>
                            
                            <div class="product-info">
                                <h3>${result.product_info.name}</h3>
                                <p><strong>✨ Expected Effects:</strong></p>
                                <ul class="effects-list">
                                    ${result.product_info.effects.map(effect => `<li>${effect}</li>`).join('')}
                                </ul>
                                <p><strong>💾 Saved to:</strong> ${result.saved_path || 'Not saved'}</p>
                            </div>
                        `;
                        resultDiv.style.display = 'block';
                    } else {
                        document.getElementById('result').innerHTML = `
                            <div class="error">
                                <h3>Error</h3>
                                <p>${result.error}</p>
                            </div>
                        `;
                        document.getElementById('result').style.display = 'block';
                    }
                } catch (error) {
                    document.getElementById('result').innerHTML = `
                        <div class="error">
                            <h3>Error</h3>
                            <p>Failed to process image: ${error.message}</p>
                        </div>
                    `;
                    document.getElementById('result').style.display = 'block';
                } finally {
                    document.getElementById('loading').style.display = 'none';
                    document.getElementById('submitBtn').disabled = false;
                }
            });
        </script>
    </body>
    </html>
    """

@app.get("/api/products")
async def get_products():
    """Get available products"""
    try:
        products = image_processor.get_available_products()
        return {"products": products}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/saved-images")
async def get_saved_images():
    """Get list of saved images"""
    try:
        images = image_processor.get_saved_images()
        return {"images": images}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/process-image")
async def process_image(
    image: UploadFile = File(...),
    product: str = Form(...)
):
    """Process uploaded image and generate before/after comparison"""
    try:
        # Validate file type
        if not image.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read image bytes
        image_bytes = await image.read()
        
        # Process image
        result = await image_processor.process_image(image_bytes, product)
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "ok", "message": "Server running successfully"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)