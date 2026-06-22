import cv2
import numpy as np
import sqlite3
from datetime import datetime
import pyttsx3

# ==========================================
# TEXT-TO-SPEECH ENGINE SETUP
# ==========================================
# Initialize the offline speaking engine
voice_engine = pyttsx3.init()

# Optional Configuration: Make the voice talk a bit faster (Normal is 200 words per minute)
voice_engine.setProperty('rate', 175)


def speak_now(text):
    """Tells the computer to speak a phrase out loud immediately."""
    try:
        voice_engine.say(text)
        voice_engine.runAndWait()  # Speaks the phrase out loud
    except Exception as e:
        pass  # Fails silently if an audio driver glitch occurs


# ==========================================
# MATHEMATICAL ANGLE CALCULATOR
# ==========================================
def calculate_angle(a, b, c):
    a, b, c = np.array(a), np.array(b), np.array(c)
    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    if angle > 180.0:
        angle = 360 - angle
    return angle


def log_mistake(exercise, error, angle, severity):
    conn = sqlite3.connect('fitness_diagnostics.db')
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute('''
                   INSERT INTO posture_logs (timestamp, exercise_type, error_type, joint_angle, severity)
                   VALUES (?, ?, ?, ?, ?)
                   ''', (now, exercise, error, round(angle, 2), severity))
    conn.commit()
    conn.close()
    print(f"⚠️ AUTOMATIC LOG: {exercise} -> {error} ({round(angle, 1)}°)")


# ==========================================
# EXERCISE EVALUATION ENGINE WITH VOICE
# ==========================================
def evaluate_workout(current_mode, landmarks, mp_pose, joints, image, hip_pixel, db_cooldown, dimensions):
    w, h = dimensions
    l_shoulder, r_shoulder, l_wrist, r_wrist, l_hip, l_elbow, l_ankle, l_knee, chin = joints

    l_shoulder_vis = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].visibility
    l_hip_vis = landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].visibility
    l_ankle_vis = landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].visibility
    l_knee_vis = landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].visibility

    if current_mode == "Idle Standing":
        cv2.putText(image, "Status: System Paused - Ready to Begin Set", (30, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                    (200, 200, 200), 1, cv2.LINE_AA)

    elif current_mode == "Pushup":
        if l_shoulder_vis > 0.6 and l_hip_vis > 0.6 and l_ankle_vis > 0.6:
            shoulder_width = np.linalg.norm(np.array(l_shoulder) - np.array(r_shoulder))
            hand_width = np.linalg.norm(np.array(l_wrist) - np.array(r_wrist))
            variant = "Diamond Pushup" if hand_width < (shoulder_width * 0.85) else "Standard Pushup"
            cv2.putText(image, f"Variant: {variant}", (30, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2,
                        cv2.LINE_AA)

            hip_angle = calculate_angle(l_shoulder, l_hip, l_ankle)
            cv2.putText(image, f"Hip Angle: {int(hip_angle)} deg", (hip_pixel[0] + 15, hip_pixel[1] + 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
            if hip_angle < 160:
                cv2.putText(image, "FORM WARNING: HIPS SAGGING", (50, 120), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3,
                            cv2.LINE_AA)
                if db_cooldown == 0:
                    log_mistake(variant, "Sagging Hips / Poor Core Tightness", hip_angle, "High")
                    speak_now("Warning. Hips are sagging. Tighten your stomach.")
                    return 90  # Increased cooldown to let voice sentence finish cleanly
        else:
            cv2.putText(image, "ERROR: STEP BACK. FULL BODY NOT VISIBLE", (30, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                        (0, 165, 255), 2, cv2.LINE_AA)

    elif current_mode == "Squat":
        if l_hip_vis > 0.6 and l_knee_vis > 0.6 and l_ankle_vis > 0.6:
            squat_depth_angle = calculate_angle(l_shoulder, l_hip, l_knee)
            cv2.putText(image, f"Depth: {int(squat_depth_angle)} deg", (hip_pixel[0] + 15, hip_pixel[1] + 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
            if 95 < squat_depth_angle < 130:
                cv2.putText(image, "FORM WARNING: SHALLOW DEPTH", (50, 120), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 165, 255),
                            3, cv2.LINE_AA)
                if db_cooldown == 0:
                    log_mistake("Standard Squat", "Partial Depth / Shallow Squat", squat_depth_angle, "Medium")
                    speak_now("Form break. Squat deeper.")
                    return 90
        else:
            cv2.putText(image, "ERROR: LOWER BODY NOT VISIBLE", (30, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 165, 255),
                        2, cv2.LINE_AA)

    elif current_mode == "Pullup":
        shoulder_width = np.linalg.norm(np.array(l_shoulder) - np.array(r_shoulder))
        hand_width = np.linalg.norm(np.array(l_wrist) - np.array(r_wrist))
        variant = "Wide Pullup" if hand_width > (shoulder_width * 1.3) else "Standard Pullup"
        cv2.putText(image, f"Variant: {variant}", (30, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2, cv2.LINE_AA)
        if chin[1] > l_wrist[1]:
            cv2.putText(image, "FORM WARNING: CHIN BELOW BAR", (50, 120), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3,
                        cv2.LINE_AA)
            if db_cooldown == 0:
                log_mistake(variant, "Incomplete Range of Motion (Half Rep)", 0.0, "High")
                speak_now("Incomplete rep. Pull your chin higher than the bar.")
                return 90

    elif current_mode == "Boxing (Striking)":
        left_elbow_angle = calculate_angle(l_shoulder, l_elbow, l_wrist)
        right_elbow_angle = calculate_angle(r_shoulder, joints[7],
                                            r_wrist)  # joints[7] is r_elbow proxy fallback mapping

        l_wrist_y = l_wrist[1]
        r_wrist_y = r_wrist[1]
        chin_y = chin[1]

        if left_elbow_angle > 160.0:
            punch_type = "Left Jab"
            cv2.putText(image, f"STRIKE: {punch_type}", (30, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2,
                        cv2.LINE_AA)
            if r_wrist_y > chin_y + 0.05:
                cv2.putText(image, "GUARD DROP: RIGHT HAND EXPOSED", (50, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.8,
                            (0, 0, 255), 2, cv2.LINE_AA)
                if db_cooldown == 0:
                    log_mistake(punch_type, "Exposed Chin / Dropped Opposite Hand Guard", left_elbow_angle, "High")
                    speak_now("Guard drop. Keep your right hand up.")
                    return 60

        elif right_elbow_angle > 160.0:
            punch_type = "Right Cross"
            cv2.putText(image, f"STRIKE: {punch_type}", (30, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2,
                        cv2.LINE_AA)
            if l_wrist_y > chin_y + 0.05:
                cv2.putText(image, "GUARD DROP: LEFT HAND EXPOSED", (50, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.8,
                            (0, 0, 255), 2, cv2.LINE_AA)
                if db_cooldown == 0:
                    log_mistake(punch_type, "Exposed Chin / Dropped Opposite Hand Guard", right_elbow_angle, "High")
                    speak_now("Guard drop. Keep your left hand up.")
                    return 60

    return db_cooldown
