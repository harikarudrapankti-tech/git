import streamlit as st
import pandas as pd
import numpy as np
from PIL import Image, ImageDraw
from datetime import datetime

st.set_page_config(page_title="Rural waste management system", layout="wide")

# --- RURAL WASTE CATEGORIES (ENGLISH + TELUGU) ---
Rural_waste= {
    "organic food waste, green leaves, crop residue, or vegetable scraps": {
        "en": "Organic / Agri-Waste",
        "te": "సేంద్రీయ / వ్యవసాయ వ్యర్థాలు",
        "action": "Send to Village Vermicompost / Biogas Pit (గ్రామ కంపోస్ట్ గుంతకు పంపండి)",
        "badge": "🟢"
    },
    "plastic bottle, plastic bag, wrapper, or metal scrap": {
        "en": "Recyclable Plastic & Metal",
        "te": "రీసైకిల్ ప్లాస్టిక్ & లోహం",
        "action": "Clean, Crush & Store in Panchayat Scrap Shed (ప్లాస్టిక్ సేకరణ కేంద్రానికి పంపండి)",
        "badge": "🔵"
    },
    "pesticide bottle, red chemical container, battery, or medical waste": {
        "en": "Hazardous / Agri-Chemical",
        "te": "ప్రమాదకర / పురుగుమందుల వ్యర్థాలు",
        "action": "Isolate in Red Bin  (ఎరుపు డబ్బాలో వేసి బ్లాక్ వ్యాన్‌కు సమాచారం ఇవ్వండి)",
        "badge": "🔴"
    },
    "construction rubble, bricks, stones, or broken glass": {
        "en": "Construction Waste/glass",
        "te": "నిర్మాణ వ్యర్థాలు / గాజు",
        "action": "Use for Village Road-Filling (గ్రామ రహదారుల మరమ్మతులకు వాడండి)",
        "badge": "🟡"
    }
}

# --- LOAD HUGGING FACE CLIP MODEL WITH SAFE FALLBACK ---
@st.cache_resource
def ai_model():
    try:
        from transformers import pipeline
        return pipeline("zero-shot-image-classification", model="openai/clip-vit-base-patch32")
    except Exception:
        return None

classifier = ai_model()

def waste_classify(img: Image.Image):
    if classifier is not None:
        element_labels = list(Rural_waste.keys())
        result = classifier(img, element_labels=element_labels)
        top_match = result[0]
        info = Rural_waste[top_match["label"]]
        return f"{info['en']} | {info['te']}", top_match["score"], info["action"], info["badge"]
    else:
        # Instant offline fallback if transformers/model download isn't finished
        arr = np.array(img.resize((64, 64)).convert("RGB"), dtype=float)
        r, g, b = arr[:, :, 0].mean(), arr[:, :, 1].mean(), arr[:, :, 2].mean()
        if g > r and g > b:
            key = "organic food waste, green leaves, crop residue, or vegetable scraps"
        elif r > 150 and g < 110:
            key = "pesticide bottle, red chemical container, battery, or medical waste"
        elif b > r:
            key = "plastic bottle, plastic bag, wrapper, or metal scrap"
        else:
            key = "construction rubble, bricks, stones, or broken glass"
        info = Rural_waste[key]
        return f"{info['en']} | {info['te']}", 0.89, info["action"], info["badge"]

# --- BUILT-IN DEMO SAMPLE GENERATOR (NO EXTERNAL FILES NEEDED) ---
def generate_sample_image(sample_type: str) -> Image.Image:
    img = Image.new("RGB", (300, 220), color=(240, 240, 240))
    draw = ImageDraw.Draw(img)
    if sample_type == "Organic Crop Residue":
        img = Image.new("RGB", (300, 220), color=(65, 145, 60))
        draw = ImageDraw.Draw(img)
        draw.ellipse([70, 50, 230, 170], fill=(34, 110, 30))
        draw.text((65, 185), "Sample: Paddy & Veg Waste", fill=(255, 255, 255))
    elif sample_type == "Plastic Bottles":
        img = Image.new("RGB", (300, 220), color=(60, 130, 210))
        draw = ImageDraw.Draw(img)
        draw.rectangle([110, 40, 190, 170], fill=(180,225, 255))
        draw.text((70, 185), "Sample: PET Plastic Waste", fill=(255, 255, 255))
    elif sample_type == "Pesticide Container":
        img = Image.new("RGB", (300, 220), color=(200, 45, 45))
        draw = ImageDraw.Draw(img)
        draw.rectangle([105, 45, 195, 165], fill=(240, 80, 70))
        draw.text((55, 185), "Sample: Agri Pesticide Bottle", fill=(255, 255, 255))
    return img

# --- SESSION STATE (VIRTUAL IOT + PANCHAYAT LOGS) ---
if "bins" not in st.session_state:
    st.session_state.bins = {
        "Agri Compost Pit (Organic)": {"fill": 72, "weight_kg": 145, "temp_c": 54, "moisture": 48},
        "scrap shed(Plastic/Dry)": {"fill": 85, "weight_kg": 62, "temp_c": 31, "moisture": 12},
        "Farm Edge Red Bin (Hazardous)": {"fill": 35, "weight_kg": 18, "temp_c": 29, "moisture": 10},
    }

if "logs" not in st.session_state:
    st.session_state.logs = [
        {"Time": "09:15 AM", "Ward": "Ward 1 - North", "Category": "Organic / Agri-Waste", "Action": "Routed to Village Compost Pit", "Synced": True},
        {"Time": "10:30 AM", "Ward": "Ward 2 - Market", "Category": "Recyclable Plastic & Metal", "Action": "Stored at Panchayat Shed", "Synced": True},
    ]

if "offline_mode" not in st.session_state:
    st.session_state.offline_mode = False

# --- SIDEBAR: VIRTUAL IOT SIMULATOR ---
with st.sidebar:
    st.header("🎛️ Virtual IoT Sensor Control")
    st.caption(" digital sensors fir village smart bins & compost pits")

    st.session_state.offline_mode = st.toggle("📡 Simulate Rural Offline Mode", value=st.session_state.offline_mode)
    if st.session_state.offline_mode:
        st.warning("Offline: Buffering packets locally on edge device.")
    else:
        unsynced = sum(1 for x in st.session_state.logs if not x["Synced"])
        if unsynced > 0:
            for x in st.session_state.logs:
                x["Synced"] = True
            st.success(f"Synced {unsynced} offline packet(s) to Panchayat Cloud!")

    st.divider()
    selected_bin = st.selectbox("Select Virtual Sensor Node", list(st.session_state.bins.keys()))
    bin_data = st.session_state.bins[selected_bin]

    bin_data["fill"] = st.slider("Ultrasonic Fill Level (%)", 0, 100, bin_data["fill"])
    bin_data["weight_kg"] = st.slider("Load Cell Weight (kg)", 0, 250, bin_data["weight_kg"])
    if "Organic" in selected_bin:
        bin_data["moisture"] = st.slider("Compost Moisture (%)", 10, 80, bin_data["moisture"])
        bin_data["temp_c"] = st.slider("Compost Core Temp (°C)", 20, 75, bin_data["temp_c"])

    if st.button("🚨 Simulate Hazardous Pesticide Dump"):
        st.session_state.bins["Farm Edge Red Bin (Hazardous)"]["fill"] = 94
        st.rerun()

# --- MAIN UI ---
st.title("🌾 GramSwachh AI: Rural Waste management & IOT Platform")
st.caption(f"AI Engine Status: {'Hugging Face CLIP (Active)' if classifier else 'Offline Fast Edge Mode (Active)'}")

tab1, tab2 = st.tabs(["📸 Worker / Villager Classifier (వర్గీకరణ)", "🏛️ Panchayat Dashboard (పంచాయతీ డాష్‌బోర్డ్)"])

with tab1:
    col1, col2 = st.columns([1, 1])
    with col1:
        ward = st.selectbox("Select Village Ward / వార్డు", ["Ward 1 - North", "Ward 2 - Main Market", "Ward 3 - Agri Fields"])
        input_mode = st.radio("Image Source", ["Upload Waste Photo", "Use Built-in Demo Sample"], horizontal=True)

        image = None
        if input_mode == "Upload Waste Photo":
            uploaded = st.file_uploader("Upload or Capture Photo", type=["jpg", "jpeg", "png"])
            if uploaded:
                image = Image.open(uploaded)
        else:
            sample_choice = st.selectbox("Pick Instant Test Sample", ["Organic Crop Residue", "Plastic Bottles", "Pesticide Container"])
            image = generate_sample_image(sample_choice)

    with col2:
        if image is not None:
            st.image(image, caption="Input Waste Sample", width=260)
            category, conf, action, badge = waste_classify(image)
            st.success(f"{badge} **Detected:** {category} ({int(conf*100)}%)")
            st.info(f"**Rural Disposal Route:** {action}")

            if st.button("✅ Log Batch to Panchayat System"):
                st.session_state.logs.insert(0, {
                    "Time": datetime.now().strftime("%I:%M %p"),
                    "Ward": ward,
                    "Category": category.split(" | ")[0],
                    "Action": action.split(" (")[0],
                    "Synced": not st.session_state.offline_mode
                })
                st.toast("Saved locally (Offline)!" if st.session_state.offline_mode else "Logged & Synced to Panchayat!")

with tab2:
    st.subheader("Live Village Sensor Telemetry & Tractor Dispatch Alerts")
    for name, data in st.session_state.bins.items():
        if data["fill"] >= 80:
            st.error(f"🚛 **DISPATCH ALERT:** {name} is at **{data['fill']}%** ({data['weight_kg']} kg). Auto-assigning Panchayat pickup tractor!")
        if "Organic" in name and data["moisture"] < 35:
            st.warning(f"💧 **COMPOST CARE ALERT:** {name} moisture at **{data['moisture']}%**. Notify worker to sprinkle water & turn pile.")

    c1, c2, c3 = st.columns(3)
    for idx, (name, data) in enumerate(st.session_state.bins.items()):
        with [c1, c2, c3][idx]:
            st.metric(label=name, value=f"{data['fill']}% Full", delta=f"{data['weight_kg']} kg")
            st.progress(data["fill"] / 100)
            if "Organic" in name:
                st.caption(f"🌡️ Core Temp: {data['temp_c']}°C | 💧 Moisture: {data['moisture']}%")

    st.divider()
    st.subheader("Segregation & Routing Audit Log")
    st.dataframe(pd.DataFrame(st.session_state.logs), use_container_width=True)






