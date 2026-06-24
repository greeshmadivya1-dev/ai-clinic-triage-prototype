import streamlit as st
import random
from datetime import datetime, timedelta

st.set_page_config(page_title="AI Clinical Triage & Scheduler", page_icon="🏥", layout="wide")

# --- Mock AI functions ---
def mock_triage(symptom_text):
    urgent_kw = ['chest pain', 'shortness of breath', 'bleeding', 'faint', 'severe']
    text = symptom_text.lower()
    if any(k in text for k in urgent_kw):
        return 'Urgent', 0.9
    elif len(text.split()) < 3:
        return 'Routine', 0.3
    else:
        return 'Priority', 0.6

def mock_entities(symptom_text):
    ents = []
    for token in ['fever', 'cough', 'pain', 'nausea', 'dizzy', 'bleeding', 'chest']:
        if token in symptom_text.lower():
            ents.append(token)
    return ents

def predict_duration(urgency):
    base = {'Urgent': 30, 'Priority': 20, 'Routine': 15}.get(urgency, 15)
    return base + random.randint(-5, 10)

def generate_slots(n=12):
    now = datetime.now().replace(minute=0, second=0, microsecond=0)
    slots = []
    for i in range(n):
        start = now + timedelta(minutes=30 * i)
        slots.append({'start': start, 'end': start + timedelta(minutes=25), 'booked': random.choice([False, False, True])})
    return slots

# --- UI ---
st.title("🏥 AI Clinical Triage & Scheduler — Prototype")
st.caption("AI Catalyst submission · Healthcare: outpatient clinic triage & scheduling")

tab1, tab2 = st.tabs(["Patient Booking Widget", "Clinician Dashboard"])

with tab1:
    st.subheader("Describe your symptoms")
    symptoms = st.text_area("Symptoms or triage notes:", height=120,
                             placeholder="e.g. I've had a fever and cough for two days...")
    if st.button("Analyze & Recommend", type="primary"):
        if not symptoms.strip():
            st.warning("Please enter symptoms to analyze.")
        else:
            urgency, score = mock_triage(symptoms)
            entities = mock_entities(symptoms)
            duration = predict_duration(urgency)

            c1, c2, c3 = st.columns(3)
            color = {"Urgent": "🔴", "Priority": "🟠", "Routine": "🟢"}[urgency]
            c1.metric("Urgency", f"{color} {urgency}", f"confidence {score}")
            c2.metric("Predicted visit duration", f"{duration} min")
            c3.metric("Entities detected", len(entities) if entities else "0")

            if entities:
                st.write("**Extracted entities:**", ", ".join(entities))

            st.subheader("Recommended slots")
            slots = generate_slots(16)
            free = sorted([s for s in slots if not s['booked']], key=lambda s: s['start'])
            for s in free[:3]:
                st.write(f"📅 {s['start'].strftime('%Y-%m-%d %H:%M')} ({s['start'].strftime('%I:%M %p')})")

            if urgency == "Urgent":
                st.error("⚠️ This case has been flagged for immediate clinician review.")

with tab2:
    st.subheader("Today's schedule (mock)")
    if st.button("Refresh schedule"):
        st.session_state["slots"] = generate_slots(16)
    if "slots" not in st.session_state:
        st.session_state["slots"] = generate_slots(16)

    for s in st.session_state["slots"]:
        status = "🔒 Booked" if s["booked"] else "🟢 Open"
        st.write(f"{s['start'].strftime('%H:%M')} – {s['end'].strftime('%H:%M')}: {status}")

    st.subheader("Flagged urgent patients (demo)")
    st.write("- Patient A — chest pain — 🔴 Urgent")
    st.write("- Patient B — severe bleeding — 🔴 Urgent")

st.divider()
st.caption("Prototype for demo purposes only — not for real clinical use. Built with Streamlit.")
