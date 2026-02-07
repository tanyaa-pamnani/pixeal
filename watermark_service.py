# watermark_service.py
import numpy as np
from PIL import Image
from imwatermark import WatermarkEncoder, WatermarkDecoder
import io
import hashlib

def compute_image_hash(image_bytes: bytes) -> str:
    """Compute SHA-256 hash of original image"""
    return hashlib.sha256(image_bytes).hexdigest()


def embed_watermark(image_bytes: bytes, tag_id: str) -> tuple:
    """
    Embed invisible watermark into image.
    Returns: (watermarked_image_bytes, original_hash)
    """
    # Compute hash of ORIGINAL image
    original_hash = compute_image_hash(image_bytes)
    
    # Load image
    img = Image.open(io.BytesIO(image_bytes))
    
    # Convert to RGB
    if img.mode != 'RGB':
        img = img.convert('RGB')
    
    # Resize if too large
    max_size = 2048
    if img.width > max_size or img.height > max_size:
        img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
    
    # Prepare watermark text (32 chars fixed length)
    wm_text = tag_id[:32].ljust(32, '0')
    
    # Convert PIL to numpy array (BGR format for OpenCV)
    img_array = np.array(img)[:, :, ::-1]  # RGB to BGR

    # Encode watermark
    encoder = WatermarkEncoder()
    encoder.set_watermark('bytes', wm_text.encode('utf-8'))
    watermarked_array = encoder.encode(img_array, 'dwtDct')

    # Convert back to PIL
    watermarked_img = Image.fromarray(watermarked_array[:, :, ::-1])  # BGR to RGB

    # Convert to bytes
    output = io.BytesIO()
    watermarked_img.save(output, format='PNG', optimize=True)
    
    print(f"✅ Watermarked image created. Hash: {original_hash[:16]}...")
    
    return output.getvalue(), original_hash


def detect_watermark(image_bytes: bytes) -> dict:
    """
    Extract watermark from image.
    Returns: {found: bool, tag_id: str}
    """
    try:
        # Load image
        img = Image.open(io.BytesIO(image_bytes))
        
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Convert PIL to numpy array
        img_array = np.array(img)[:, :, ::-1]  # RGB to BGR

        # Decode watermark
        decoder = WatermarkDecoder('bytes', 256)
        watermark_bytes = decoder.decode(img_array, 'dwtDct')

        tag_id = watermark_bytes.decode('utf-8', errors='ignore').strip('0').strip()
        
        if tag_id and len(tag_id) > 0:
            print(f"✅ Watermark found: {tag_id}")
            return {"found": True, "tag_id": tag_id}
        else:
            print("❌ No watermark detected")
            return {"found": False, "tag_id": None}
    
    except Exception as e:
        print(f"❌ Detection error: {e}")
        return {"found": False, "tag_id": None}
