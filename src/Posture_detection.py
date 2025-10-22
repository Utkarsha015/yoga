import cv2
import mediapipe as mp
import numpy as np
from .utils import validate_vrikshasana 

# --- MediaPipe Initialization (THE FINAL FIX) ---
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils
# Lower detection confidence and set model complexity for better real-world detection
pose = mp_pose.Pose(
    static_image_mode=True, 
    model_complexity=1, 
    min_detection_confidence=0.3, # Lowered from 0.5 to detect poses more readily
    enable_segmentation=True
)

def detect_pose_landmarks(image):
    """Detects pose landmarks in a single image."""
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    results = pose.process(image_rgb)
    return results

def draw_landmarks_on_image(image, results):
    """Draws skeleton and displays Vrikshasana detection status."""
    annotated_image = image.copy()
    
    status_text = "ERROR: NO PERSON FOUND"
    status_color = (0, 0, 255) # Red (BGR format)

    if results and results.pose_landmarks:
        # A person was detected! Now check for Vrikshasana.
        
        # 1. Draw Skeleton
        mp_drawing.draw_landmarks(
            annotated_image, 
            results.pose_landmarks, 
            mp_pose.POSE_CONNECTIONS,
            mp_drawing.DrawingSpec(color=(245,117,66), thickness=2, circle_radius=2), 
            mp_drawing.DrawingSpec(color=(245,66,230), thickness=2, circle_radius=2)
        )
        
        # 2. Validate Vrikshasana
        is_vrikshasana = validate_vrikshasana(results.pose_landmarks.landmark)
        
        if is_vrikshasana:
            status_text = "VRIKSHASANA DETECTED"
            status_color = (0, 255, 0) # Green (BGR format)
        else:
            status_text = "Pose Detected (NOT VRIKSHASANA)"
            status_color = (255, 255, 0) # Yellow (BGR format)

    # 3. Display Status Text
    cv2.putText(
        annotated_image, 
        status_text, 
        (50, 50), 
        cv2.FONT_HERSHEY_SIMPLEX, 1, status_color, 2, cv2.LINE_AA
    )
    
    # 4. DEBUG/VISIBILITY FIX: Resize the image before sending
    max_dim = 800
    h, w, _ = annotated_image.shape
    if h > max_dim or w > max_dim:
        scale = max_dim / max(h, w)
        annotated_image = cv2.resize(annotated_image, (int(w * scale), int(h * scale)))
            
    return annotated_image