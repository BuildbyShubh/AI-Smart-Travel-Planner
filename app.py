import os
from io import BytesIO

import streamlit as st
from dotenv import load_dotenv
from google import genai
from city_data import CITY_DATA

from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

# ==========================================
# Page Configuration
# ==========================================

st.set_page_config(
    page_title="AI Smart Travel Planner",
    page_icon="🌍",
    layout="wide"
)

# ==========================================
# Load Environment Variables
# ==========================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("❌ Gemini API Key not found.")
    st.info("Please add GEMINI_API_KEY in your .env file.")
    st.stop()

# ==========================================
# Gemini Client
# ==========================================

client = genai.Client(api_key=api_key)

# ==========================================
# Smart Cache
# ==========================================

travel_cache = {}

# ==========================================
# PDF Generator
# ==========================================

def create_pdf(text):

    buffer = BytesIO()

    doc = SimpleDocTemplate(buffer)

    styles = getSampleStyleSheet()

    story = []

    for line in text.split("\n"):

        if line.strip():

            story.append(
                Paragraph(line, styles["BodyText"])
            )

    doc.build(story)

    buffer.seek(0)

    return buffer


# ==========================================
# Sidebar
# ==========================================

with st.sidebar:

    st.title("🌍 Travel Planner")

    st.markdown("---")

    st.subheader("Enter Trip Details")

    source = st.text_input(
        "📍 Starting Location"
    )

    destination = st.text_input(
        "🏝 Destination"
    )

    budget = st.selectbox(
        "💰 Budget",
        [
            "Low",
            "Medium",
            "High"
        ]
    )

    days = st.slider(
        "📅 Duration (Days)",
        min_value=1,
        max_value=15,
        value=3
    )

    trip_type = st.selectbox(
        "🎯 Trip Type",
        [
            "Solo",
            "Family",
            "Friends",
            "Couple",
            "Business"
        ]
    )

    generate = st.button(
        "🚀 Generate Travel Plan",
        use_container_width=True
    )

    st.markdown("---")

    st.subheader("✨ Features")

    st.success("✔ AI Powered Itinerary")

    st.success("✔ Budget Planning")

    st.success("✔ Hotel Suggestions")

    st.success("✔ Local Food Guide")

    st.success("✔ Packing Checklist")

    st.success("✔ PDF Download")

# ==========================================
# Main Page
# ==========================================

st.title("🌍 AI Smart Travel Planner")

st.write(
    """
Plan your perfect trip with the help of Google's Gemini AI.

Simply enter your travel details in the sidebar and generate a complete itinerary including hotels, food, attractions, budget, packing list and safety tips.
"""
)

st.info(
    "💡 Tip: Enter complete city names for better recommendations."
)

st.divider()

# ==========================================
# Generate Travel Plan
# ==========================================

if generate:

    if source.strip() == "" or destination.strip() == "":

        st.warning(
            "Please enter both Source and Destination."
        )

        st.stop()

    cache_key = (
        source.lower(),
        destination.lower(),
        budget,
        days,
        trip_type
    )

    if cache_key in travel_cache:

        st.success("✅ Loaded from Cache")

        result = travel_cache[cache_key]

    else:
        city_info = CITY_DATA.get(destination.title())
        local_information = ""
        
        if city_info:
            st.subheader("📍 Local Travel Information")
            col1, col2 = st.columns(2)
            with col1:
                st.success(f"🗓 Best Time to Visit\n\n{city_info['best_time']}")
                st.info("🍜 Famous Foods\n\n• " + "\n• ".join(city_info["foods"]))
            with col2:
                st.info("📍 Must Visit Places\n\n• " + "\n• ".join(city_info["places"]))
                st.warning("🎒 Packing Essentials\n\n• " + "\n• ".join(city_info["packing"]))
            
            st.divider()
            
            local_information = f"""
Best Time to Visit:
{city_info['best_time']}

Famous Tourist Attractions:
{', '.join(city_info['places'])}

Famous Local Foods:
{', '.join(city_info['foods'])}

Packing Suggestions:
{', '.join(city_info['packing'])}
"""

        prompt = f"""
You are an expert travel planner.

Create a professional travel itinerary.

Source:
{source}

Destination:
{destination}

Budget:
{budget}

Duration:
{days} days

Trip Type:
{trip_type}

Local Context:
{local_information}

Include:
# 🌍 Trip Overview
# 📅 Day-wise Itinerary
# 💰 Budget Breakdown
# 🏨 Hotels
# 🍜 Local Foods
# 📍 Tourist Attractions
# 🎒 Packing Checklist
# 🛡 Safety Tips
# 🌤 Best Time To Visit

Make the response detailed, practical and well formatted.
"""

        with st.spinner("Generating your AI Travel Plan..."):
            try:
                response = client.models.generate_content(
                    model="gemini-flash-latest",
                    contents=prompt
                )
                result = response.text
                travel_cache[cache_key] = result
            except Exception as e:
                st.error("❌ Failed to generate travel plan.")
                st.exception(e)
                st.stop()

    # ==========================================
    # Display Result
    # ==========================================

    st.success("✅ Travel Plan Generated Successfully!")

    st.markdown(result)

    pdf = create_pdf(result)

    st.download_button(
        label="📄 Download Travel Plan as PDF",
        data=pdf,
        file_name="AI_Travel_Plan.pdf",
        mime="application/pdf",
        use_container_width=True
    )

# ==========================================
# Travel Tips Section
# ==========================================

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 💡 Travel Tip")
    st.info(
        "Keep digital copies of important documents such as your ID, passport, tickets, and hotel bookings."
    )

with col2:
    st.markdown("### 🌤 Weather")
    st.info(
        "Always check the destination's weather forecast before packing."
    )

with col3:
    st.markdown("### 💳 Budget")
    st.info(
        "Keep some emergency cash and use digital payments whenever possible."
    )

# ==========================================
# About the Application
# ==========================================

st.divider()

with st.expander("ℹ About This Application"):

    st.write("""
AI Smart Travel Planner is an AI-powered application that generates personalized
travel itineraries based on your destination, budget, travel duration, and trip type.

### Features

- 🌍 Personalized AI Travel Plans
- 📅 Day-wise Itinerary
- 💰 Budget Estimation
- 🏨 Hotel Recommendations
- 🍜 Local Food Suggestions
- 📍 Tourist Attractions
- 🎒 Packing Checklist
- 🛡 Safety Tips
- 📄 PDF Download
- ⚡ Smart Cache
""")

# ==========================================
# Footer
# ==========================================

st.divider()

st.markdown(
    """
<center>

### 🌍 AI Smart Travel Planner

Developed by **Shubham Sharma**

Made with ❤️ using **Python, Streamlit and Google Gemini AI**

</center>
""",
    unsafe_allow_html=True
)
