from flask import Flask, request, jsonify, send_file
from PIL import Image, ImageDraw, ImageFont
import io
import secrets
from blockchain_service import BlockchainService

# Initialize Flask
app = Flask(__name__)

def add_watermark(image, tag_id, position='bottom-right'):
    """Add invisible watermark tag to image"""
    draw = ImageDraw.Draw(image)
    
    # Use default font
    try:
        font = ImageFont.truetype("arial.ttf", 20)
    except:
        font = ImageFont.load_default()
    
    # Get text size
    bbox = draw.textbbox((0, 0), tag_id, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    # Calculate position
    width, height = image.size
    if position == 'bottom-right':
        x = width - text_width - 10
        y = height - text_height - 10
    elif position == 'bottom-left':
        x = 10
        y = height - text_height - 10
    elif position == 'top-right':
        x = width - text_width - 10
        y = 10
    else:  # top-left
        x = 10
        y = 10
    
    # Add semi-transparent text
    draw.text((x, y), tag_id, fill=(255, 255, 255, 128), font=font)
    
    return image

# Initialize blockchain service
blockchain = BlockchainService()

@app.route('/')
def home():
    return jsonify({
        'message': 'Blockchain Watermark API',
        'endpoints': {
            '/api/watermark': 'Add watermark only',
            '/api/watermark-and-register': 'Add watermark + blockchain registration',
            '/api/verify-image': 'Verify image on blockchain',
            '/api/blockchain-stats': 'Get blockchain statistics'
        }
    })

@app.route('/api/watermark', methods=['POST'])
def watermark():
    """Add watermark only (no blockchain)"""
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    file = request.files['image']
    tag_id = request.form.get('tag_id', secrets.token_hex(8))
    position = request.form.get('position', 'bottom-right')
    
    # Read and process image
    img = Image.open(file)
    watermarked = add_watermark(img, tag_id, position)
    
    # Save to bytes
    output = io.BytesIO()
    watermarked.save(output, format='PNG')
    output.seek(0)
    
    return send_file(
        output,
        mimetype='image/png',
        as_attachment=True,
        download_name=f'watermarked_{tag_id}.png'
    )


@app.route('/api/watermark-and-register', methods=['POST'])
@app.route('/api/watermark-and-register', methods=['POST'])
def watermark_and_register():
    """Add watermark AND register on blockchain"""
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    file = request.files['image']
    tag_id = request.form.get('tag_id', secrets.token_hex(8))
    
    # Read raw bytes from stream
    image_data = file.stream.read()
    
    # Calculate hash
    image_hash = blockchain.calculate_image_hash(image_data)
    
    # Open image from bytes
    img = Image.open(io.BytesIO(image_data))
    watermarked = add_watermark(img, tag_id)
    
    # Save watermarked image
    output = io.BytesIO()
    watermarked.save(output, format='PNG')
    output.seek(0)
    
    # Register on blockchain
    print(f"🔍 Hash: {image_hash}")
    try:
        result = blockchain.register_image(image_hash, tag_id)
        print(f"📊 Result: {result}")
        
        if result['success']:
            print(f"✅ TX: {result['transaction_hash']}")
            return send_file(
                output,
                mimetype='image/png',
                as_attachment=True,
                download_name=f'watermarked_{tag_id}.png',
                headers={
                    'X-Tag-ID': tag_id,
                    'X-Image-Hash': image_hash,
                    'X-Transaction-Hash': result['transaction_hash'],
                    'X-Block-Number': str(result['block_number'])
                }
            )
        else:
            print(f"❌ Failed: {result.get('error')}")
            return jsonify({'error': result.get('error')}), 500
    except Exception as e:
        print(f"💥 Error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500



@app.route('/api/verify-image', methods=['POST'])
def verify_image():
    """Verify if image is registered on blockchain"""
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    file = request.files['image']
    image_bytes = file.read()
    
    # Calculate hash
    image_hash = blockchain.calculate_image_hash(image_bytes)
    
    # Check blockchain
    details = blockchain.get_image_details(image_hash)
    
    return jsonify(details)

@app.route('/api/blockchain-stats', methods=['GET'])
def blockchain_stats():
    """Get blockchain statistics"""
    return jsonify({
        'total_images': blockchain.get_total_images(),
        'contract_address': blockchain.contract_address,
        'network': 'Sepolia Testnet'
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
