from flask import Flask, render_template, request, send_file, jsonify, url_for
import os
from werkzeug.utils import secure_filename
from image_processor import cartoonify
import cv2
import uuid
from datetime import datetime

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB limit
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'webp'}

# Ensure directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('static/images', exist_ok=True)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        # Generate unique filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        filename = f"{timestamp}_{uuid.uuid4().hex[:8]}.jpg"
        original_path = os.path.join(app.config['UPLOAD_FOLDER'], f"original_{filename}")
        cartoon_path = os.path.join(app.config['UPLOAD_FOLDER'], f"cartoon_{filename}")
        
        # Save original
        file.save(original_path)
        
        # Process image with parameters
        try:
            edge = int(request.form.get('edge', 5))
            color = int(request.form.get('color', 8))
            blur = int(request.form.get('blur', 5))
            
            img = cv2.imread(original_path)
            if img is None:
                raise ValueError("Invalid image file")
                
            cartoon = cartoonify(img, edge, color, blur)
            cv2.imwrite(cartoon_path, cartoon)
            
            return jsonify({
                'original': url_for('download_file', filename=f"original_{filename}"),
                'cartoon': url_for('download_file', filename=f"cartoon_{filename}"),
                'filename': filename
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    return jsonify({'error': 'Allowed file types are png, jpg, jpeg, webp'}), 400

@app.route('/download/<filename>')
def download_file(filename):
    return send_file(os.path.join(app.config['UPLOAD_FOLDER'], filename))

if __name__ == '__main__':
    app.run(debug=True)