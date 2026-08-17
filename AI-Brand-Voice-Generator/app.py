import os
import json
import re
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="AI Brand Voice Generator",
    page_icon="✨",
    layout="wide",
)

# ---------- Helpers ----------
def get_api_key():
    try:
        secret_key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        secret_key = ""
    return secret_key or os.getenv("GEMINI_API_KEY", "")

def get_client(api_key):
    return genai.Client(api_key=api_key)

def clean_json(text):
    text = text.strip()
    text = re.sub(r"^```json\s*", "", text, flags=re.I)
    text = re.sub(r"^```\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()

def analyze_brand_voice(client, samples, brand_name, industry, audience):
    joined = "\n\n".join(
        [f"Sample {i+1}:\n{s.strip()}" for i, s in enumerate(samples) if s.strip()]
    )

    prompt = f"""
You are an expert brand strategist and copywriter.

Analyze the following brand writing samples and create a concise brand voice profile.
Do not copy the samples. Identify the writing characteristics that should guide future
content generation.

Brand name: {brand_name or "Not provided"}
Industry: {industry or "Not provided"}
Target audience: {audience or "Not provided"}

Writing samples:
{joined}

Return ONLY valid JSON with exactly these keys:
tone, style, emotion, vocabulary, sentence_structure, rhythm, cta_style, keywords, avoid

For keywords, return an array of 5-10 useful words/phrases.
For avoid, return an array of 3-8 things the brand voice should avoid.
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.4,
            response_mime_type="application/json",
        ),
    )
    return json.loads(clean_json(response.text))

def generate_content(client, voice, content_type, topic, audience, extra_instructions):
    prompt = f"""
You are an expert marketing copywriter.

Create ORIGINAL marketing content using the brand voice profile below.
The goal is to sound consistent with the brand without copying any sample text.

BRAND VOICE PROFILE:
{json.dumps(voice, indent=2)}

CONTENT TYPE:
{content_type}

TOPIC:
{topic}

TARGET AUDIENCE:
{audience or "General target audience"}

ADDITIONAL INSTRUCTIONS:
{extra_instructions or "None"}

Rules:
1. Follow the brand tone, vocabulary, rhythm, sentence style, emotional attitude and CTA style.
2. Do not copy phrases or sentences from any source material.
3. Make the output original and useful.
4. Match the requested content type.
5. Do not mention that AI was used.
6. Return only the final marketing content, with no analysis or explanation.
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.8,
        ),
    )
    return response.text.strip()

# ---------- UI ----------
st.title("✨ AI Brand Voice Generator")
st.caption("Create original marketing content that stays consistent with your brand voice.")

with st.sidebar:
    st.header("⚙️ Configuration")
    api_key_input = st.text_input(
        "Gemini API Key",
        type="password",
        value="",
        help="For deployment, store GEMINI_API_KEY in Streamlit Secrets instead.",
    )
    st.info(
        "For a deployed app, add GEMINI_API_KEY under Streamlit Cloud → "
        "Settings → Secrets. Never commit your API key to GitHub."
    )

api_key = api_key_input.strip() or get_api_key()

if not api_key:
    st.warning("Add your Gemini API key in the sidebar or Streamlit Secrets to start.")
    st.stop()

client = get_client(api_key)

if "voice_profile" not in st.session_state:
    st.session_state.voice_profile = None

tab1, tab2 = st.tabs(["🎯 Brand Voice Setup", "✍️ Content Generator"])

with tab1:
    st.subheader("1. Tell us about your brand")

    c1, c2 = st.columns(2)
    with c1:
        brand_name = st.text_input("Brand Name", placeholder="e.g. TechNova")
        industry = st.text_input("Industry", placeholder="e.g. SaaS / Technology")
    with c2:
        audience = st.text_input(
            "Target Audience",
            placeholder="e.g. Startup founders and small businesses",
        )

    st.subheader("2. Add your existing brand writing")
    st.write("Add at least 2-3 examples. Taglines, social posts, emails or website copy work well.")

    samples = []
    for i in range(5):
        value = st.text_area(
            f"Brand Sample {i+1}",
            height=100,
            placeholder="Paste an example of your existing brand content...",
            key=f"sample_{i}",
        )
        if value.strip():
            samples.append(value)

    if st.button("🔍 Analyze Brand Voice", type="primary", use_container_width=True):
        if len(samples) < 2:
            st.error("Please provide at least 2 brand samples.")
        else:
            with st.spinner("Analyzing your brand voice with Gemini..."):
                try:
                    st.session_state.voice_profile = analyze_brand_voice(
                        client, samples, brand_name, industry, audience
                    )
                    st.success("Brand voice analyzed successfully!")
                except Exception as exc:
                    st.error(f"Could not analyze the brand voice: {exc}")

    if st.session_state.voice_profile:
        st.divider()
        st.subheader("🧠 Detected Brand Voice")
        voice = st.session_state.voice_profile

        cols = st.columns(4)
        cards = [
            ("Tone", voice.get("tone", "")),
            ("Style", voice.get("style", "")),
            ("Emotion", voice.get("emotion", "")),
            ("Rhythm", voice.get("rhythm", "")),
        ]
        for col, (label, value) in zip(cols, cards):
            with col:
                st.metric(label, value)

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Vocabulary**")
            st.write(voice.get("vocabulary", ""))
            st.markdown("**Sentence Structure**")
            st.write(voice.get("sentence_structure", ""))
            st.markdown("**CTA Style**")
            st.write(voice.get("cta_style", ""))
        with c2:
            st.markdown("**Preferred Keywords**")
            st.write(", ".join(voice.get("keywords", [])))
            st.markdown("**Avoid**")
            st.write(", ".join(voice.get("avoid", [])))

with tab2:
    st.subheader("Generate New Content")

    if not st.session_state.voice_profile:
        st.info("First analyze your brand voice in the 'Brand Voice Setup' tab.")
    else:
        content_type = st.selectbox(
            "Content Type",
            [
                "Instagram Post",
                "LinkedIn Post",
                "Marketing Email",
                "Tagline",
                "Ad Headline",
                "Blog Introduction",
                "Product Description",
            ],
        )

        topic = st.text_area(
            "What should the content be about?",
            placeholder="e.g. Launching our new AI productivity platform",
            height=120,
        )

        audience2 = st.text_input(
            "Target Audience (optional)",
            value=audience if "audience" in locals() else "",
        )

        extra = st.text_area(
            "Additional Instructions (optional)",
            placeholder="e.g. Keep it under 100 words and include a strong call-to-action.",
            height=100,
        )

        if st.button("🚀 Generate Content", type="primary", use_container_width=True):
            if not topic.strip():
                st.error("Please enter a topic.")
            else:
                with st.spinner("Creating brand-consistent content..."):
                    try:
                        result = generate_content(
                            client,
                            st.session_state.voice_profile,
                            content_type,
                            topic,
                            audience2,
                            extra,
                        )
                        st.session_state.generated_content = result
                    except Exception as exc:
                        st.error(f"Could not generate content: {exc}")

        if st.session_state.get("generated_content"):
            st.divider()
            st.subheader("✨ Generated Content")
            st.text_area(
                "Your content",
                value=st.session_state.generated_content,
                height=300,
                label_visibility="collapsed",
            )
            st.download_button(
                "⬇️ Download as TXT",
                data=st.session_state.generated_content,
                file_name="generated_brand_content.txt",
                mime="text/plain",
            )

st.divider()
st.caption("Built with Streamlit + Google Gemini Generative AI")
