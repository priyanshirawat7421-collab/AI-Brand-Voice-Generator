import os
import json
from typing import List
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from google import genai
from google.genai import types

app = FastAPI(
    title="AI Brand Voice Generator API",
    version="1.0.0",
    description="API for brand voice analysis and marketing content generation.",
)

class BrandAnalysisRequest(BaseModel):
    brand_name: str = ""
    industry: str = ""
    audience: str = ""
    samples: List[str]

class GenerateRequest(BaseModel):
    voice_profile: dict
    content_type: str
    topic: str
    audience: str = ""
    additional_instructions: str = ""

def get_client():
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY is not configured.")
    return genai.Client(api_key=key)

@app.get("/")
def root():
    return {"message": "AI Brand Voice Generator API is running"}

@app.post("/analyze-brand")
def analyze_brand(request: BrandAnalysisRequest):
    if len([s for s in request.samples if s.strip()]) < 2:
        raise HTTPException(status_code=400, detail="At least 2 samples are required.")

    client = get_client()
    samples = "\n\n".join(
        f"Sample {i+1}:\n{s}" for i, s in enumerate(request.samples) if s.strip()
    )

    prompt = f"""
Analyze these brand writing samples and create a concise brand voice profile.

Brand: {request.brand_name}
Industry: {request.industry}
Audience: {request.audience}

Samples:
{samples}

Return ONLY valid JSON with:
tone, style, emotion, vocabulary, sentence_structure, rhythm, cta_style, keywords, avoid
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.4,
            response_mime_type="application/json",
        ),
    )

    try:
        return json.loads(response.text)
    except Exception:
        raise HTTPException(status_code=500, detail="Gemini returned invalid JSON.")

@app.post("/generate-content")
def generate(request: GenerateRequest):
    client = get_client()

    prompt = f"""
Create original {request.content_type} content.

Brand voice profile:
{json.dumps(request.voice_profile, indent=2)}

Topic:
{request.topic}

Audience:
{request.audience}

Additional instructions:
{request.additional_instructions}

Follow the brand voice. Do not copy sample wording. Return only the final content.
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.8),
    )

    return {"content": response.text.strip()}
