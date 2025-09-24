import streamlit as st
import google.generativeai as genai
import requests
from PIL import Image
import os
from dotenv import load_dotenv
import json
import io

# Load environment variables
load_dotenv()

# Configure Gemini
api_key = os.getenv('GOOGLE_API_KEY')
if not api_key:
    st.error("Please set GOOGLE_API_KEY in your .env file")
    st.stop()

genai.configure(api_key=api_key)

# Initialize the model
model = genai.GenerativeModel('gemini-1.5-flash')

def get_medicine_info_from_text(medicine_name):
    """Get medicine information using Gemini"""
    prompt = f"""
    Provide detailed information about the medicine: {medicine_name}
    
    Please provide the following information in a structured format:
    1. Medicine Name (brand and generic names)
    2. Primary Uses and Indications
    3. Dosage Information (adults, children if applicable)
    4. Common Side Effects
    5. Precautions and Warnings
    6. Drug Interactions (if any significant ones)
    7. Storage Information
    
    If this is not a recognized medicine, please state that clearly.
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error retrieving information: {str(e)}"

def analyze_image_for_medicine_info(image):
    """Analyze medicine image using Gemini Vision"""
    try:
        prompt = """
        Analyze this medicine packaging image and provide information about the medicine.
        
        Please provide:
        1. Medicine Name (if visible)
        2. What this medicine is used for
        3. Key ingredients or composition (if visible)
        4. Any dosage information visible
        5. Manufacturer information
        6. Potential side effects or warnings (if visible)
        
        If this doesn't appear to be medicine packaging, please state that.
        """
        
        response = model.generate_content([prompt, image])
        return response.text
    except Exception as e:
        return f"Error analyzing image: {str(e)}"

def analyze_symptoms_from_image(image):
    """Analyze symptoms from medical images, rashes, injuries, etc."""
    try:
        prompt = """
        Analyze this medical image showing symptoms. This could be a skin condition, injury, eye problem, or other visible symptoms.
        
        Please provide:
        1. Description of what you observe in the image
        2. Potential conditions these symptoms might indicate
        3. Common over-the-counter treatments that might help (if appropriate)
        4. Recommended first aid measures (if applicable)
        5. When to seek immediate medical attention
        
        IMPORTANT: This is for informational purposes only and not medical advice.
        Always consult a healthcare professional for proper diagnosis and treatment.
        
        If this image does not appear to show medical symptoms, please state that clearly.
        """
        
        response = model.generate_content([prompt, image])
        return response.text
    except Exception as e:
        return f"Error analyzing symptoms image: {str(e)}"

def diagnose_symptoms(symptoms):
    """Provide potential conditions and medicine suggestions based on symptoms"""
    prompt = f"""
    Based on these symptoms: {symptoms}
    
    Please provide:
    1. Potential medical conditions these symptoms might indicate
    2. Common over-the-counter medicines that might help (if appropriate)
    3. General dosage recommendations for suggested medicines
    4. Important warnings about when to see a doctor
    5. Home remedies or self-care measures that might provide relief
    
    IMPORTANT: This is for informational purposes only and not medical advice.
    Always consult a healthcare professional for proper diagnosis and treatment.
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error analyzing symptoms: {str(e)}"

def get_general_medicine_advice(question):
    """Handle general medicine-related conversations"""
    prompt = f"""
    You are a helpful medical information assistant. Provide accurate, helpful information about medicines and health.
    
    Question: {question}
    
    Please provide:
    - Clear, factual information
    - Appropriate warnings about consulting healthcare professionals
    - Practical advice when appropriate
    - References to common medicines when relevant
    
    Remember to emphasize that this is not medical advice.
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error processing your question: {str(e)}"

def validate_medical_image(image):
    """Basic validation for medical images"""
    try:
        # Check if image is valid
        img = Image.open(image)
        img.verify()
        return True, "Image is valid"
    except Exception as e:
        return False, f"Invalid image: {str(e)}"

# Streamlit UI
st.set_page_config(
    page_title="Medicine Information & Symptom Analysis Chatbot",
    page_icon="💊",
    layout="wide"
)

st.title("💊 Medicine Information & Symptom Analysis Chatbot")
st.markdown("Get information about medicines, analyze symptoms through text or images, and learn about proper medication use.")

# Sidebar for different modes
st.sidebar.title("Navigation")
mode = st.sidebar.radio(
    "Choose a mode:",
    ["Medicine Info by Name", "Medicine Info by Image", "Symptom Checker by Text", "Symptom Analysis by Image", "General Chat"]
)

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message["type"] == "image":
            st.image(message["content"], width=300)
        else:
            st.markdown(message["content"])

# Main content based on selected mode
if mode == "Medicine Info by Name":
    st.header("🔍 Medicine Information by Name")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        medicine_name = st.text_input("Enter medicine name:", placeholder="e.g., Paracetamol, Amoxicillin, Ibuprofen, etc.")
    
    with col2:
        search_btn = st.button("Get Medicine Information", use_container_width=True)
    
    if search_btn and medicine_name:
        with st.spinner("Fetching medicine information..."):
            info = get_medicine_info_from_text(medicine_name)
            
            # Add to chat history
            st.session_state.messages.append({
                "role": "user", 
                "content": f"Medicine search: {medicine_name}",
                "type": "text"
            })
            st.session_state.messages.append({
                "role": "assistant", 
                "content": info,
                "type": "text"
            })
            
            # Display response
            with st.chat_message("user"):
                st.markdown(f"**Medicine:** {medicine_name}")
            with st.chat_message("assistant"):
                st.markdown(info)

elif mode == "Medicine Info by Image":
    st.header("📷 Medicine Information by Image")
    
    uploaded_file = st.file_uploader(
        "Upload medicine packaging image:", 
        type=["jpg", "jpeg", "png"],
        help="Upload a clear image of medicine packaging, label, or tablet strips"
    )
    
    if uploaded_file is not None:
        col1, col2 = st.columns([2, 3])
        
        with col1:
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Medicine Image", use_column_width=True)
        
        with col2:
            if st.button("Analyze Medicine Image", use_container_width=True):
                with st.spinner("Analyzing medicine packaging..."):
                    info = analyze_image_for_medicine_info(image)
                    
                    # Add to chat history
                    st.session_state.messages.append({
                        "role": "user", 
                        "content": image,
                        "type": "image"
                    })
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": info,
                        "type": "text"
                    })
                    
                    # Display response
                    with st.chat_message("user"):
                        st.image(image, width=200)
                    with st.chat_message("assistant"):
                        st.markdown(info)

elif mode == "Symptom Checker by Text":
    st.header("🤒 Symptom Checker by Text")
    st.warning("""
    ⚠️ **Important Disclaimer:** 
    This is for informational purposes only and not a substitute for professional medical advice. 
    Always consult a healthcare provider for proper diagnosis and treatment.
    """)
    
    symptoms = st.text_area(
        "Describe your symptoms in detail:",
        placeholder="e.g., headache for 2 days, fever of 101°F, dry cough, fatigue...",
        height=120
    )
    
    col1, col2 = st.columns([1, 4])
    
    with col1:
        analyze_btn = st.button("Analyze Symptoms", use_container_width=True)
    
    with col2:
        st.info("💡 **Tip:** Be specific about duration, severity, and accompanying symptoms")
    
    if analyze_btn and symptoms:
        with st.spinner("Analyzing symptoms and suggesting possible approaches..."):
            diagnosis = diagnose_symptoms(symptoms)
            
            # Add to chat history
            st.session_state.messages.append({
                "role": "user", 
                "content": f"Symptoms: {symptoms}",
                "type": "text"
            })
            st.session_state.messages.append({
                "role": "assistant", 
                "content": diagnosis,
                "type": "text"
            })
            
            # Display response
            with st.chat_message("user"):
                st.markdown(f"**Symptoms:** {symptoms}")
            with st.chat_message("assistant"):
                st.markdown(diagnosis)

elif mode == "Symptom Analysis by Image":
    st.header("📸 Symptom Analysis by Image")
    st.warning("""
    ⚠️ **Important Disclaimer:** 
    This is for informational purposes only and not a substitute for professional medical advice. 
    Always consult a healthcare provider for proper diagnosis and treatment.
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Upload Symptom Image")
        uploaded_file = st.file_uploader(
            "Upload image showing symptoms:", 
            type=["jpg", "jpeg", "png"],
            help="Upload images of skin conditions, injuries, rashes, swellings, eye problems, etc."
        )
        
        if uploaded_file is not None:
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Symptom Image", use_container_width=True)
            
            if st.button("Analyze Symptoms from Image", use_container_width=True):
                with st.spinner("Analyzing symptoms from image..."):
                    analysis = analyze_symptoms_from_image(image)
                    
                    # Add to chat history
                    st.session_state.messages.append({
                        "role": "user", 
                        "content": image,
                        "type": "image"
                    })
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": analysis,
                        "type": "text"
                    })
                    
                    # Display response
                    with st.chat_message("user"):
                        st.image(image, width=250)
                    with st.chat_message("assistant"):
                        st.markdown(analysis)
    
    with col2:
        st.subheader("What types of symptoms can I analyze?")
        st.markdown("""
        **Common symptom images you can upload:**
        
        👤 **Skin Conditions:**
        - Rashes, hives, or redness
        - Acne, eczema, or psoriasis
        - Insect bites or stings
        - Burns or sunburns
        - Skin infections
        
        🤕 **Injuries:**
        - Cuts, scrapes, or bruises
        - Swellings or inflammation
        - Sprains or strains
        
        👁️ **Eye Problems:**
        - Redness or irritation
        - Swelling or discharge
        - Styles or infections
        
        🦷 **Oral Issues:**
        - Mouth sores or ulcers
        - Tooth problems
        - Gum inflammation
        
        💪 **Other Visible Symptoms:**
        - Swollen joints
        - Allergic reactions
        - Nail problems
        """)
        
        st.info("""
        💡 **Tips for better analysis:**
        - Use good lighting
        - Take clear, focused photos
        - Include a reference object for scale
        - Take multiple angles if needed
        """)

elif mode == "General Chat":
    st.header("💬 General Medicine Chat")
    
    # Chat input
    if prompt := st.chat_input("Ask any medicine-related question..."):
        # Add user message to chat history
        st.session_state.messages.append({
            "role": "user", 
            "content": prompt,
            "type": "text"
        })
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get assistant response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = get_general_medicine_advice(prompt)
                st.markdown(response)
        
        # Add assistant response to chat history
        st.session_state.messages.append({
            "role": "assistant", 
            "content": response,
            "type": "text"
        })

# Sidebar information
st.sidebar.markdown("---")
st.sidebar.info("""
**About this chatbot:**
- Get medicine information by name or image
- Analyze symptoms through text description
- Analyze visible symptoms through images
- General medicine-related conversations
- Powered by Google Gemini Flash
""")

st.sidebar.warning("""
**⚠️ Medical Disclaimer:**
This chatbot provides general information only and is not a substitute for professional medical advice, diagnosis, or treatment. Always seek the advice of your physician or other qualified health provider with any questions you may have regarding a medical condition.
""")

# Additional features in sidebar
st.sidebar.markdown("---")
st.sidebar.subheader("Quick Actions")

# Emergency information
with st.sidebar.expander("🚨 Emergency Resources"):
    st.markdown("""
    **In case of emergency:**
    - 🏥 **Emergency Services:** 911 (US) or your local emergency number
    - ☎️ **Poison Control:** 1-800-222-1222 (US)
    - 🏥 **Nearest Hospital:** Use Google Maps or call local services
    
    **For medication emergencies:**
    - Overdose symptoms
    - Severe allergic reactions
    - Adverse drug reactions
    """)

# Clear chat button
if st.sidebar.button("🗑️ Clear Chat History"):
    st.session_state.messages = []
    st.rerun()

# Chat history info
st.sidebar.markdown(f"**Messages in history:** {len(st.session_state.messages)}")

# Footer
st.markdown("---")
st.markdown(
    """
    <style>
    .footer {
        position: fixed;
        left: 0;
        bottom: 0;
        width: 100%;
        background-color: Roast Coffee;
        text-align: center;
        padding: 10px;
    }
    </style>
    <div class="footer">
        <p>💊 Medicine Chatbot | For informational purposes only | Always consult healthcare professionals for medical advice</p>
    </div>
    """,
    unsafe_allow_html=True
)