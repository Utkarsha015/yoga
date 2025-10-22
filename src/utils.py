import numpy as np
from mediapipe.python.solutions import pose as mp_pose_solutions 

def calculate_angle(a, b, c):
    """Calculates the angle (in degrees) between three 3D points."""
    a = np.array(a) 
    b = np.array(b) 
    c = np.array(c) 
    
    if np.linalg.norm(b-a) == 0 or np.linalg.norm(b-c) == 0:
        return 0

    ba = a - b
    bc = c - b
    
    cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
    angle = np.arccos(np.clip(cosine_angle, -1.0, 1.0))
    return np.degrees(angle)

def validate_vrikshasana(landmarks):
    """
    Checks if the detected pose matches Vrikshasana (Tree Pose) criteria.
    """
    
    def get_coords(landmark_enum):
        l = landmarks[landmark_enum.value]
        return [l.x, l.y, l.z] 

    # --- 1. Get Landmarks ---
    r_hip = get_coords(mp_pose_solutions.PoseLandmark.RIGHT_HIP)
    r_knee = get_coords(mp_pose_solutions.PoseLandmark.RIGHT_KNEE)
    r_ankle = get_coords(mp_pose_solutions.PoseLandmark.RIGHT_ANKLE)
    r_elbow = get_coords(mp_pose_solutions.PoseLandmark.RIGHT_ELBOW)
    r_shoulder = get_coords(mp_pose_solutions.PoseLandmark.RIGHT_SHOULDER)
    l_hip = get_coords(mp_pose_solutions.PoseLandmark.LEFT_HIP)
    l_knee = get_coords(mp_pose_solutions.PoseLandmark.LEFT_KNEE)
    l_ankle = get_coords(mp_pose_solutions.PoseLandmark.LEFT_ANKLE)
    l_elbow = get_coords(mp_pose_solutions.PoseLandmark.LEFT_ELBOW)
    l_shoulder = get_coords(mp_pose_solutions.PoseLandmark.LEFT_SHOULDER)
    
    # --- 2. Calculate Angles ---
    r_knee_angle = calculate_angle(r_hip, r_knee, r_ankle)
    l_knee_angle = calculate_angle(l_hip, l_knee, l_ankle)
    r_elbow_angle = calculate_angle(r_shoulder, r_elbow, get_coords(mp_pose_solutions.PoseLandmark.RIGHT_WRIST))
    l_elbow_angle = calculate_angle(l_shoulder, l_elbow, get_coords(mp_pose_solutions.PoseLandmark.LEFT_WRIST))

    # --- 3. Vrikshasana Validation Logic ---
    
    # A. Arms Must Be Straight and Up (Threshold: > 135 degrees)
    arms_straight = (r_elbow_angle > 135) and (l_elbow_angle > 135)
    
    # B. Leg Condition Check: One straight leg (standing leg) (Threshold: > 165 degrees)
    is_r_leg_straight = (r_knee_angle > 165)
    is_l_leg_straight = (l_knee_angle > 165)
    
    num_straight_legs = is_r_leg_straight + is_l_leg_straight
    
    # C. Raised Knee Must Be Bent (Threshold: < 155 degrees)
    if num_straight_legs == 1:
        if is_r_leg_straight:
            bent_knee_angle = l_knee_angle
            standing_hip_y = r_hip[1] 
            raised_hip_y = l_hip[1]
        else:
            bent_knee_angle = r_knee_angle
            standing_hip_y = l_hip[1] 
            raised_hip_y = r_hip[1]
            
        is_knee_bent = (bent_knee_angle < 155)
    else:
        return False
        
    # D. Torso Check: Ensure the body is mostly upright (Hips are roughly level)
    # Tolerance set to 0.2 for robust detection
    torso_upright = abs(standing_hip_y - raised_hip_y) < 0.2 

    # E. Final Check
    if arms_straight and is_knee_bent and torso_upright:
        return True
    
    return False