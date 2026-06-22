import streamlit as st
import sqlite3
import pandas as pd
import os

# Set up the look and title of the web page
st.set_page_config(page_title="AI Personal Trainer - Form Analytics", layout="wide", page_icon="🏋️‍♂️")

st.title("🏋️‍♂️ AI Personal Trainer: Visual Form Dashboard")
st.markdown(
    "This dashboard reads mistakes caught by your camera and tells you exactly how to fix them with visual animation guides.")


# ==========================================
# 1. FETCH DATA FROM SQLITE DATABASE
# ==========================================
def load_workout_data():
    """Connects to the database file and loads the log table into a Pandas DataFrame."""
    try:
        conn = sqlite3.connect('fitness_diagnostics.db')
        query = "SELECT * FROM posture_logs ORDER BY id DESC"
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    except Exception as e:
        return pd.DataFrame()


# Load the data
df = load_workout_data()

# ==========================================
# 2. UI LAYOUT & DATA VISUALIZATION
# ==========================================
if df.empty:
    st.info(
        "💡 No mistakes recorded yet! Run your `app.py` script, do an exercise in front of your camera, and refresh this page.")
else:
    # Top Row: Metric Cards
    total_mistakes = len(df)
    high_severity = len(df[df['severity'] == 'High'])

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Total Mistakes Caught", value=total_mistakes)
    with col2:
        st.metric(label="Bad Mistakes (Fix Immediately)", value=high_severity, delta_color="inverse")
    with col3:
        most_common_error = df['error_type'].mode().iloc[0] if not df.empty else "None"
        st.metric(label="Your Biggest Problem Area", value=most_common_error)

    st.markdown("---")

    # Split Screen Layout: Left side shows raw data logs, Right side shows how to fix it
    left_column, right_column = st.columns(2)

    with left_column:
        st.subheader("📋 Your Mistake History Logs")
        st.markdown("Here is a list of every mistake the AI saw you make during your workout.")

        display_df = df.rename(columns={
            'timestamp': 'Date & Time',
            'exercise_type': 'Exercise Name',
            'error_type': 'Mistake Caught',
            'joint_angle': 'Your Arm/Leg Angle',
            'severity': 'How Bad Is It?'
        })
        st.dataframe(display_df, use_container_width=True, hide_index=True)

    with right_column:
        st.subheader("📖 Simple Coaching & Visual Form Guide")
        st.markdown(
            "Select a mistake from the box below to see tips and an animated demonstration of the correct form:")

        # Create a dropdown menu listing unique errors found in the database
        unique_errors = df['error_type'].unique()
        selected_error = st.selectbox("Choose a mistake to fix:", unique_errors)

        # 🤖 USER-FRIENDLY COACHING MESSAGES WITH LIVE DYNAMIC ANIMATION RENDERS
        if "Sagging Hips" in selected_error:
            st.error("🚨 **The Problem: Your hips are dropping too low (Pushups)**")
            st.markdown("""
            * **Why it is bad:** Your belly is dropping toward the floor because your stomach is loose. This pinches your lower back.
            * **How to fix it easily:** Tighten your abs, squeeze your butt, and keep your body straight like a flat wooden plank.
            """)

            gif_path = "assets/pushup_correct.gif"
            if os.path.exists(gif_path):
                st.image(gif_path, caption="Perfect Form Demonstration: Straight Body Line", use_container_width=True)
            else:
                st.warning(
                    "📥 Place a 'pushup_correct.gif' inside your project's 'assets' folder to see the animation here!")

        elif "Flared Elbows" in selected_error:
            st.warning("⚠️ **The Problem: Your elbows are sticking out too far (Diamond Pushups)**")
            st.markdown("""
            * **Why it is bad:** Letting your arms point out to the sides puts painful stress on your shoulders instead of working your triceps.
            * **How to fix it easily:** Tuck your elbows backward toward your ribs at a narrow arrow shape.
            """)

            gif_path = "assets/diamond_correct.gif"
            if os.path.exists(gif_path):
                st.image(gif_path, caption="Perfect Form Demonstration: Arrow Shape Arms", use_container_width=True)
            else:
                st.warning(
                    "📥 Place a 'diamond_correct.gif' inside your project's 'assets' folder to see the animation here!")

        elif "Shallow Squat" in selected_error or "Partial Depth" in selected_error:
            st.error("🚨 **The Problem: You are not squatting deep enough (Squats)**")
            st.markdown("""
            * **Why it is bad:** You are stopping halfway down, which prevents your leg and thigh muscles from working effectively.
            * **How to fix it easily:** Sit lower! Sit all the way down until your thighs are completely parallel to the ground like sitting on a low chair.
            """)

            gif_path = "assets/squat_correct.gif"
            if os.path.exists(gif_path):
                st.image(gif_path, caption="Perfect Form Demonstration: Thighs Parallel to Ground",
                         use_container_width=True)
            else:
                st.warning(
                    "📥 Place a 'squat_correct.gif' inside your project's 'assets' folder to see the animation here!")

        elif "Incomplete Range of Motion" in selected_error or "CHIN BELOW BAR" in selected_error:
            st.error("🚨 **The Problem: Your chin did not pull over the bar (Pull-Ups)**")
            st.markdown("""
            * **Why it is bad:** Dropping down too early means you are missing out on building upper back and lat strength.
            * **How to fix it easily:** Pull yourself completely up until your chin safely clears the height bar plane.
            """)

            gif_path = "assets/pullup_correct.gif"
            if os.path.exists(gif_path):
                st.image(gif_path, caption="Perfect Form Demonstration: Full Vertical Range of Motion",
                         use_container_width=True)
            else:
                st.warning(
                    "📥 Place a 'pullup_correct.gif' inside your project's 'assets' folder to see the animation here!")

        elif "Exposed Chin" in selected_error or "Dropped" in selected_error:
            st.error("🥊 **The Problem: You dropped your hand and left your face open (Boxing)**")
            st.markdown("""
            * **Why it is bad:** Relaxing your non-punching hand down to your ribs leaves your chin completely open to a counter-punch.
            * **How to fix it easily:** Keep your defensive hand glued tightly to your cheekbone, and tuck your chin behind your punching shoulder.
            """)

            gif_path = "assets/boxing_correct.gif"
            if os.path.exists(gif_path):
                st.image(gif_path, caption="Perfect Tactical Form: High Guard and Tucked Chin",
                         use_container_width=True)
            else:
                st.warning(
                    "📥 Place a 'boxing_correct.gif' inside your project's 'assets' folder to see the animation here!")
