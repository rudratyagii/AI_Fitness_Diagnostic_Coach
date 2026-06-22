import cv2
import mediapipe as mp
import numpy as np
import fitness_logic as fl

# Initial local database configuration step
fl.sqlite3.connect('fitness_diagnostics.db').close()

mp_drawing, mp_pose = mp.solutions.drawing_utils, mp.solutions.pose
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
db_cooldown = 0

with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        results = pose.process(image)
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        h, w, _ = frame.shape

        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark

            # Pack key skeletal node coordinate arrays
            l_shoulder = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
                          landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]
            r_shoulder = [landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x,
                          landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y]
            l_hip = [landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].x, landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].y]
            l_knee = [landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].x,
                      landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].y]
            l_ankle = [landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].x,
                       landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].y]
            l_wrist = [landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].x,
                       landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].y]
            r_wrist = [landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].x,
                       landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].y]
            l_elbow = [landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].x,
                       landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].y]
            chin = [landmarks[mp_pose.PoseLandmark.NOSE.value].x, landmarks[mp_pose.PoseLandmark.NOSE.value].y]

            # Calculate live hip/knee alignment angle to gauge knee extension
            knee_angle = fl.calculate_angle(l_shoulder, l_hip, l_ankle)

            # Extract pure vertical Y-coordinates (index 1) for structural layout checks
            l_shoulder_y = l_shoulder[1]
            l_hip_y = l_hip[1]
            l_wrist_y = l_wrist[1]
            chin_y = chin[1]

            # 🥊 AUTOMATED CLASSIFICATION STATE MACHINE
            # 1. If hands are elevated up guarding the face while standing, activate Boxing Mode
            if l_wrist_y < l_hip_y and abs(l_wrist_y - chin_y) < 0.20 and knee_angle > 160.0:
                current_mode = "Boxing (Striking)"
            # 2. Check vertical Y-distance between shoulder and hip to determine horizontal layout
            elif abs(l_shoulder_y - l_hip_y) < 0.15:
                current_mode = "Pushup"
            # 3. If hands cross above the height plane of the shoulders, activate Pullup Mode
            elif l_wrist_y < l_shoulder_y:
                current_mode = "Pullup"
            # 4. If standing straight upright with legs extended, set system state to Idle
            elif knee_angle > 165.0:
                current_mode = "Idle Standing"
            # 5. Default residual state handles Squats
            else:
                current_mode = "Squat"

            # Color-code UI text based on system activity (Gray for resting, Pink for exercising)
            mode_color = (128, 128, 128) if current_mode == "Idle Standing" else (255, 105, 180)
            cv2.putText(image, f"AI AUTOMATION MODE: {current_mode}", (30, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, mode_color, 2, cv2.LINE_AA)

            # Map coordinates to absolute monitor pixels for overlay labels
            shoulder_px = tuple(np.multiply(l_shoulder, [w, h]).astype(int))
            hip_px = tuple(np.multiply(l_hip, [w, h]).astype(int))
            knee_px = tuple(np.multiply(l_knee, [w, h]).astype(int))

            if current_mode != "Idle Standing":
                cv2.putText(image, "SHOULDER", (shoulder_px[0] + 15, shoulder_px[1]), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                            (0, 255, 255), 1, cv2.LINE_AA)
                cv2.putText(image, "HIP", (hip_px[0] + 15, hip_px[1]), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1,
                            cv2.LINE_AA)
                cv2.putText(image, "KNEE", (knee_px[0] + 15, knee_px[1]), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255),
                            1, cv2.LINE_AA)

            # Delegate spatial checking vectors to our isolated backend logic functions
            joints = [l_shoulder, r_shoulder, l_wrist, r_wrist, l_hip, l_elbow, l_ankle, l_knee, chin]
            db_cooldown = fl.evaluate_workout(current_mode, landmarks, mp_pose, joints, image, hip_px, db_cooldown,
                                              (w, h))

            if db_cooldown > 0:
                db_cooldown -= 1

            # Render the structural skeleton joints on screen
            mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

        # Windows overlay rendering configurations
        cv2.namedWindow('AI Diagnostic Feed', cv2.WINDOW_NORMAL)
        cv2.setWindowProperty('AI Diagnostic Feed', cv2.WND_PROP_TOPMOST, 1)
        cv2.imshow('AI Diagnostic Feed', image)

        if cv2.waitKey(30) & 0xFF == ord('q'):
            break

cap.release()
cv2.destroyAllWindows()
