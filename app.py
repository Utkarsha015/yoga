from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
import os
import io
import cv2

# --- IMPORT CORE LOGIC ---
# Using the full import path ensures visibility when running 'flask run'
try:
    from src.Posture_detection import detect_pose_landmarks, draw_landmarks_on_image
    from src.utils import calculate_angle, validate_vrikshasana 
except ImportError as e:
    # This block keeps the app from crashing due to import errors during the startup phase
    print(f"FATAL: Could not import necessary modules. Did you run 'pip install' and is app.py outside the src folder? Error: {e}")
    def detect_pose_landmarks(img): return None
    def draw_landmarks_on_image(img, results): return img

app = Flask(__name__)
CORS(app) 

UPLOAD_FOLDER = 'temp_uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/api/detect_pose', methods=['POST'])
def detect_pose_endpoint():
    if 'file' not in request.files:
        return jsonify({"error": "No file part in the request"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    file_type = file.mimetype
    if 'video' in file_type:
        return jsonify({"error": "Video processing is not yet enabled. Please use image."}), 400

    filename = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(filename)

    try:
        image = cv2.imread(filename)
        results = detect_pose_landmarks(image)
        processed_image = draw_landmarks_on_image(image, results)
        
        success, encoded_image = cv2.imencode('.png', processed_image)
        if not success:
            raise Exception("Failed to encode processed image.")
            
        return send_file(
            io.BytesIO(encoded_image.tobytes()),
            mimetype='image/png',
            as_attachment=False
        )

    except Exception as e:
        app.logger.error(f"Processing error: {e}")
        return jsonify({"error": f"Processing failed: {str(e)}"}), 500
        
    finally:
        if os.path.exists(filename):
            os.remove(filename)

if __name__ == '__main__':
    # Set FLASK_APP environment variable and run the application
    os.environ['FLASK_APP'] = 'app.py'
    app.run(host='0.0.0.0', port=5000, debug=True)