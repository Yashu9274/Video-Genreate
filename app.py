import streamlit as st
import google.generativeai as genai
from PIL import Image

# --- Application Configuration ---
st.set_page_config(page_title="AI Video Script Generator", page_icon="🎬", layout="wide")

st.title("🎬 AI Video Script Generator")
st.markdown("Upload a reference image and describe your video to get a 60-second, scene-by-scene script with generation prompts and Hindi audio.")

# --- Sidebar for API Key ---
if "GEMINI_API_KEY" in st.secrets:
    api_key = st.secrets["GEMINI_API_KEY"]
else:
    with st.sidebar:
        st.header("⚙️ Configuration")
        api_key = st.text_input("Enter your Gemini API Key:", type="password")
        st.markdown("[Get your API key here](https://aistudio.google.com/app/apikey)")
# --- Main Interface ---
col1, col2 = st.columns([1, 1])

with col1:
    st.header("1. Inputs")
    uploaded_file = st.file_uploader("Upload Reference Image (JPG, PNG)", type=["jpg", "jpeg", "png"])
    video_style = st.text_area(
        "What kind of video do you want?",
        placeholder="e.g., A high-energy promotional video for a Science Expo...",
        height=100
    )
    
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption="Reference Image", use_container_width=True)

with col2:
    st.header("2. Generated Script")
    generate_btn = st.button("🚀 Generate Video Script", use_container_width=True)

# --- Processing Logic ---
if generate_btn:
    if not api_key:
        st.error("Please enter your Gemini API Key in the sidebar.")
    elif uploaded_file is None:
        st.error("Please upload a reference image.")
    elif not video_style:
        st.error("Please describe the kind of video you want.")
    else:
        with st.spinner("Analyzing image and drafting your 60-second script..."):
            try:
                # Configure the Gemini API
                genai.configure(api_key=api_key)
                
                # Using gemini-1.5-flash for speed and multimodal capabilities
                model = genai.GenerativeModel('gemini-2.5-flash')
                
                # System Prompt for strict timing and Hindi audio
                system_prompt = f"""
                You are an expert AI video director and scriptwriter. 
                I am providing you with a reference image and a specific video style/theme requested by the user: "{video_style}".

                Your task is to generate a cohesive 60-second video script divided into exactly 6 sequential scenes. Each scene must last exactly 10 seconds.

                Strict Constraints:
                1. Narrative Flow: The 6 scenes must connect seamlessly to tell a logical story based on the user's theme and the provided image.
                2. Voiceover/Dialogue: All spoken dialogue, voiceovers, or on-screen text MUST be in Hindi (written in Devanagari script).
                3. The /gemini-omni-prompt: For each scene, write a highly detailed text-to-video generation prompt. This prompt must prioritize:
                   - Strict facial and physical consistency with the subject/elements in the reference image.
                   - Specific camera angles, movements (e.g., slow pan, drone shot), and cinematic lighting instructions.
                   - Ultra-realistic textures and background details.

                Output Format:
                Structure the response exactly as follows for all 6 scenes:

                **Scene [Number] (Timecode - Timecode)**
                * **Action:** [Brief description of the scene's action]
                * **Omni-Prompt:** [/gemini-omni-prompt format: Subject description maintaining strict consistency with the reference image, action, camera angle, lighting, environment, 8k resolution, photorealistic...]
                * **Audio (Hindi):** [Hindi Voiceover or Dialogue]
                """
                
                # Send the prompt and the image to Gemini
                response = model.generate_content([system_prompt, image])
                
                # Display the result
                st.success("Script Generated Successfully!")
                st.markdown(response.text)
                
            except Exception as e:
                st.error(f"An error occurred: {e}")
