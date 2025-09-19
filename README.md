# Beauty Product Before/After Image Generator

A web application that allows users to upload their photos and generate realistic before/after comparison images using AI-powered beauty product effects.

## Features

- **Image Upload**: Upload any photo of yourself
- **Product Selection**: Choose from 3 beauty products:
  - **PeptiPROTECT**: Sun Protection & Glow
  - **PeptiLIGHTEN**: Brightening & Even Tone  
  - **PeptiLIFT**: Anti-Aging & Firming
- **AI Enhancement**: Uses advanced image processing techniques to create realistic enhanced images
- **Before/After Comparison**: Automatically creates side-by-side comparison images
- **Beautiful UI**: Modern, responsive web interface

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Setup (Optional)

The application now uses image processing techniques instead of AI generation, so no API keys are required. However, if you want to use the `.env` file for future enhancements, you can create one:

```
# Optional - not required for current functionality
OPENAI_API_KEY=your_actual_api_key_here
```

### 3. Run the Application

```bash
python main.py
```

The application will start on `http://localhost:8000`

## How to Use

1. **Open the application** in your web browser at `http://localhost:8000`
2. **Upload your photo** using the file input
3. **Select a product** from the dropdown menu
4. **Click "Generate Before/After Image"**
5. **Wait for processing** (this takes just a few seconds)
6. **View your result** - a side-by-side comparison will be displayed

## API Endpoints

- `GET /` - Main web interface
- `POST /process-image` - Process uploaded image and generate before/after
- `GET /api/products` - Get list of available products
- `GET /health` - Health check endpoint

## Technical Details

- **Backend**: FastAPI with Python
- **Image Processing**: PIL (Pillow) with advanced filtering and enhancement techniques
- **Enhancement**: Custom algorithms for skin smoothing, color correction, and beauty effects
- **Frontend**: HTML/CSS/JavaScript with modern responsive design
- **File Handling**: Base64 encoding for image processing

## Product Effects

### PeptiPROTECT - Sun Protection & Glow
- Subtle natural tanning effect (5% skin tone enhancement)
- Complete removal of sunspots and age spots
- Significant reduction in fine lines and wrinkles
- Enhanced skin texture and smoothness
- Healthy, radiant glow
- Improved skin elasticity

### PeptiLIGHTEN - Brightening & Even Tone
- Gentle skin tone lightening (10% brightness increase)
- Complete removal of dark spots and sun damage
- Dramatic reduction in fine lines and wrinkles
- Perfectly even skin tone
- Enhanced skin clarity and brightness
- Youthful, luminous appearance

### PeptiLIFT - Anti-Aging & Firming
- Dramatic skin firming and lifting effect
- 10% increase in youthful appearance
- Perfectly even skin tone maintained
- Significant improvement in skin elasticity
- Reduction of loose or sagging skin
- Smooth, tight, youthful skin texture

## Requirements

- Python 3.8+
- No external API keys required
- Works offline after installation

## Notes

- Image processing is fast and takes only a few seconds
- No external API costs or credits required
- Uploaded images are processed in memory and not stored permanently
- The system works best with clear, well-lit photos of faces
- Enhancement effects are applied using advanced image processing algorithms
