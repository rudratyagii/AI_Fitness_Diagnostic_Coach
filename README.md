# 🏋️‍♂️ Full-Stack AI Personal Trainer & Combat Analytics Platform

An end-to-end, real-time Full-Stack AI application designed to evaluate athletic form and combat striking posture. The system captures live video streams, applies vector trigonometry to identify posture errors, logs violations securely into an SQL database, and displays simple corrective guides on a custom web dashboard.

## 📺 Project Demo Video
*👉 [Replace this text with a link to your 60-second recorded screen demo video!]*

## 🚀 Key Features Built From Scratch

- **Real-Time Body Tracking:** Uses Google MediaPipe Pose and OpenCV to map 33 body points smoothly on standard computers without needing a heavy graphics card.
- **Auto-Exercise State Machine:** Automatically switches modes between **Pushups (Standard & Diamond), Squats, Pull-Ups, and Boxing Strikes (Jabs & Crosses)** by measuring body plane angles.
- **System Rest State (Idle Filter):** Suspends warnings when standing completely straight (>165° leg angle) to prevent database clutter while resting between sets.
- **Relational Data Storage:** Captures time-stamped form violations using parameterized SQL queries to protect data insertion logs.
- **UX-Optimized Coaching Frontend:** Extracts database history logs into an interactive Streamlit web dashboard to provide clear, actionable coaching cues in plain English.
- **Live Speaking AI Voice:** Integrated an offline Text-to-Speech coaching engine to deliver instant audio corrections without lagging the video loop.

## 🏛️ System Architecture Design

The project is built using a clean, decoupled **Modular Software Architecture**:
1. **Presentation Layer (Frontend):** `dashboard.py` (Streamlit web dashboard)
2. **Logic Processing Layer (Backend):** `app.py` (OpenCV framework loop) & `fitness_logic.py` (Mathematics Heuristics)
3. **Storage Layer (Database):** `fitness_diagnostics.db` (SQLite Database system)

## 🛠️ Technology Stack Used

- **Language:** Python
- **AI & Computer Vision:** OpenCV, Google MediaPipe (v0.10.14)
- **Data Analytics:** NumPy, Pandas
- **Database Engine:** SQLite3
- **Web UI Framework:** Streamlit
- **Audio Synthesis:** PyTTSx3

## 💻 How to Run the Project Locally

1. Clone the repository:
   ```bash
   git clone https://github.com
   ```
2. Install dependencies:
   ```bash
   pip install opencv-python mediapipe==0.10.14 numpy pandas streamlit pyttsx3
   ```
3. Run the tracking engine:
   ```bash
   python app.py
   ```
4. Run the frontend web app:
   ```bash
   python -m streamlit run dashboard.py
   ```
