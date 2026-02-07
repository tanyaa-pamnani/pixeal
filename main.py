# main.py
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from watermark_service import embed_watermark, detect_watermark

app = FastAPI(title="Watermark API")

# Allow browser extension to call API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


@app.post("/embed")
async def embed_endpoint(
    image: UploadFile = File(...),
    tag_id: str = Form(...)
):
    """Embed watermark into image"""
    try:
        # Read image
        image_bytes = await image.read()
        
        # Check size
        if len(image_bytes) > MAX_FILE_SIZE:
            raise HTTPException(400, "File too large (max 10MB)")
        
        print(f"📥 Embedding watermark: {tag_id}")
        
        # Embed watermark
        watermarked_bytes, original_hash = embed_watermark(image_bytes, tag_id)
        
        # Return watermarked image
        return Response(
            content=watermarked_bytes,
            media_type="image/png",
            headers={
                "X-Original-Hash": original_hash,
                "X-Tag-ID": tag_id,
                "Content-Disposition": f"attachment; filename=protected_{image.filename}"
            }
        )
    
    except Exception as e:
        print(f"❌ Error: {e}")
        raise HTTPException(500, str(e))


@app.post("/detect")
async def detect_endpoint(image: UploadFile = File(...)):
    """Detect watermark from image"""
    try:
        image_bytes = await image.read()
        
        if len(image_bytes) > MAX_FILE_SIZE:
            raise HTTPException(400, "File too large")
        
        print(f"🔍 Detecting watermark...")
        
        result = detect_watermark(image_bytes)
        
        return {
            "success": True,
            "found": result["found"],
            "tag_id": result["tag_id"],
            "message": "Watermark detected" if result["found"] else "No watermark"
        }
    
    except Exception as e:
        raise HTTPException(500, str(e))


@app.get("/health")
def health():
    """Check if API is running"""
    return {"status": "healthy", "service": "Watermark API"}


@app.get("/")
def root():
    """Welcome message"""
    return {
        "message": "Watermark API v1.0",
        "endpoints": ["/embed", "/detect", "/health"],
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Watermark API on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
