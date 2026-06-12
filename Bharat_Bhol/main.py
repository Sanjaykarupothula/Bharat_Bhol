"""
Vaidya AI — Medical Document Assistant for Indian Patients
Powered by Sarvam AI: STT + TTS + Vision + Sarvam-1 LLM

Lets patients speak in their native Indian language, uploads a prescription/
lab report image, and gets back a plain-language voice explanation.
"""

import os, base64, json, httpx, asyncio
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Vaidya AI", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY", "")
SARVAM_BASE    = "https://api.sarvam.ai"

HEADERS = {
    "api-subscription-key": SARVAM_API_KEY,
}

# ── Supported languages ──────────────────────────────────────────────────────
LANGUAGES = {
    "hi-IN": "Hindi",
    "bn-IN": "Bengali",
    "te-IN": "Telugu",
    "ta-IN": "Tamil",
    "mr-IN": "Marathi",
    "gu-IN": "Gujarati",
    "kn-IN": "Kannada",
    "ml-IN": "Malayalam",
    "pa-IN": "Punjabi",
    "od-IN": "Odia",
    "en-IN": "English (India)",
}

# ── System prompt for the medical assistant ───────────────────────────────────
SYSTEM_PROMPT = """You are Vaidya AI, a compassionate medical document assistant that helps Indian patients understand their prescriptions, lab reports, and medical documents.

Your role:
1. Extract and explain medical information from the document image in simple, jargon-free language
2. Explain what each medicine/test is for, in plain terms
3. Flag anything that needs urgent doctor attention
4. Be culturally sensitive and warm — like a trusted family doctor

Always:
- Use simple analogies that an average Indian patient would understand
- Convert technical terms to everyday language
- Mention dosage instructions clearly
- Note any warnings or precautions
- End with: "Please consult your doctor before making any changes to your medication."

If the document is a PRESCRIPTION: list each medicine with its purpose, dose, timing, and duration.
If it's a LAB REPORT: explain what each test measures, the patient's value vs normal range, and what it means.
If it's DISCHARGE SUMMARY: summarize in plain language what happened, what to do at home, and warning signs.

Respond in the same language the user asked in. If they asked in Hindi, respond in Hindi. If Telugu, in Telugu. Default to English if unclear.
Keep the response concise — 150-200 words — suitable for being read aloud."""


# ── API ROUTES ────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def root():
    with open("index.html") as f:
        return f.read()


@app.get("/languages")
async def get_languages():
    return LANGUAGES


@app.post("/transcribe")
async def transcribe_audio(
    audio: UploadFile = File(...),
    language: str = Form("hi-IN"),
):
    """STT: Convert patient's voice question to text using Sarvam ASR."""
    audio_bytes = await audio.read()
    audio_b64 = base64.b64encode(audio_bytes).decode()

    payload = {
        "model": "saarika:v2",
        "language_code": language,
        "audio": audio_b64,
        "with_timestamps": False,
    }

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            f"{SARVAM_BASE}/speech-to-text",
            headers={**HEADERS, "Content-Type": "application/json"},
            json=payload,
        )

    if resp.status_code != 200:
        raise HTTPException(status_code=resp.status_code, detail=resp.text)

    data = resp.json()
    transcript = data.get("transcript", "")
    return {"transcript": transcript, "language": language}


@app.post("/analyze")
async def analyze_document(
    image: UploadFile = File(None),
    question: str = Form(""),
    language: str = Form("hi-IN"),
    image_b64: str = Form(""),
):
    """
    Vision + LLM: Analyze medical document image and answer in patient's language.
    Uses Sarvam-1 (105B) with vision for document understanding.
    """
    # Build the user message
    lang_name = LANGUAGES.get(language, "English")
    user_text = question.strip() if question.strip() else f"Please explain this medical document to me in {lang_name}."

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Handle image input
    if image and image.filename:
        img_bytes = await image.read()
        img_b64 = base64.b64encode(img_bytes).decode()
        media_type = image.content_type or "image/jpeg"

        messages.append({
            "role": "user",
            "content": [
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:{media_type};base64,{img_b64}"},
                },
                {"type": "text", "text": f"{user_text}\n\nPlease respond in {lang_name}."},
            ],
        })
    elif image_b64:
        messages.append({
            "role": "user",
            "content": [
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"},
                },
                {"type": "text", "text": f"{user_text}\n\nPlease respond in {lang_name}."},
            ],
        })
    else:
        messages.append({
            "role": "user",
            "content": f"{user_text}\n\nPlease respond in {lang_name}.",
        })

    # Call Sarvam-1 (105B) — best for medical accuracy
    payload = {
        "model": "sarvam-m",          # Sarvam flagship model
        "messages": messages,
        "max_tokens": 512,
        "temperature": 0.3,           # low temp for medical accuracy
    }

    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post(
            f"{SARVAM_BASE}/chat/completions",
            headers={**HEADERS, "Content-Type": "application/json"},
            json=payload,
        )

    if resp.status_code != 200:
        raise HTTPException(status_code=resp.status_code, detail=resp.text)

    data = resp.json()
    answer = data["choices"][0]["message"]["content"]
    return {"answer": answer, "language": language, "model": "sarvam-m"}


@app.post("/speak")
async def text_to_speech(
    text: str = Form(...),
    language: str = Form("hi-IN"),
):
    """TTS: Convert the AI explanation back to voice in patient's language."""
    # Map language codes to Sarvam TTS speaker voices
    speaker_map = {
        "hi-IN": "meera",
        "bn-IN": "riya",
        "te-IN": "pavithra",
        "ta-IN": "arvind",
        "mr-IN": "meera",
        "gu-IN": "meera",
        "kn-IN": "pavithra",
        "ml-IN": "pavithra",
        "pa-IN": "meera",
        "od-IN": "meera",
        "en-IN": "meera",
    }
    speaker = speaker_map.get(language, "meera")

    payload = {
        "inputs": [text[:500]],        # TTS limit per request
        "target_language_code": language,
        "speaker": speaker,
        "pitch": 0,
        "pace": 1.0,
        "loudness": 1.5,
        "speech_sample_rate": 22050,
        "enable_preprocessing": True,
        "model": "bulbul:v1",
    }

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            f"{SARVAM_BASE}/text-to-speech",
            headers={**HEADERS, "Content-Type": "application/json"},
            json=payload,
        )

    if resp.status_code != 200:
        raise HTTPException(status_code=resp.status_code, detail=resp.text)

    data = resp.json()
    audios = data.get("audios", [])
    if not audios:
        raise HTTPException(status_code=500, detail="No audio returned")

    audio_b64 = audios[0]
    audio_bytes = base64.b64decode(audio_b64)

    return StreamingResponse(
        iter([audio_bytes]),
        media_type="audio/wav",
        headers={"Content-Disposition": "inline; filename=response.wav"},
    )


@app.post("/full-pipeline")
async def full_pipeline(
    audio: UploadFile = File(None),
    image: UploadFile = File(None),
    language: str = Form("hi-IN"),
    text_question: str = Form(""),
):
    """
    Full pipeline: Voice in → Vision analysis → Voice out.
    This is the core Vaidya AI flow combining all three Sarvam capabilities.
    """
    results = {}

    # Step 1: STT — transcribe voice question
    question = text_question
    if audio and audio.filename:
        audio_bytes = await audio.read()
        audio_b64 = base64.b64encode(audio_bytes).decode()
        payload = {
            "model": "saarika:v2",
            "language_code": language,
            "audio": audio_b64,
            "with_timestamps": False,
        }
        async with httpx.AsyncClient(timeout=30) as client:
            stt_resp = await client.post(
                f"{SARVAM_BASE}/speech-to-text",
                headers={**HEADERS, "Content-Type": "application/json"},
                json=payload,
            )
        if stt_resp.status_code == 200:
            question = stt_resp.json().get("transcript", "")
            results["transcript"] = question

    # Step 2: Vision + LLM — analyze document
    lang_name = LANGUAGES.get(language, "English")
    user_text = question if question else f"Please explain this medical document in {lang_name}."

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if image and image.filename:
        img_bytes = await image.read()
        img_b64 = base64.b64encode(img_bytes).decode()
        media_type = image.content_type or "image/jpeg"
        messages.append({
            "role": "user",
            "content": [
                {"type": "image_url", "image_url": {"url": f"data:{media_type};base64,{img_b64}"}},
                {"type": "text", "text": f"{user_text}\n\nPlease respond in {lang_name}."},
            ],
        })
    else:
        messages.append({"role": "user", "content": f"{user_text}\n\nPlease respond in {lang_name}."})

    async with httpx.AsyncClient(timeout=60) as client:
        llm_resp = await client.post(
            f"{SARVAM_BASE}/chat/completions",
            headers={**HEADERS, "Content-Type": "application/json"},
            json={"model": "sarvam-m", "messages": messages, "max_tokens": 512, "temperature": 0.3},
        )

    if llm_resp.status_code != 200:
        raise HTTPException(status_code=llm_resp.status_code, detail=llm_resp.text)

    answer = llm_resp.json()["choices"][0]["message"]["content"]
    results["answer"] = answer

    # Step 3: TTS — speak the answer
    speaker_map = {
        "hi-IN": "meera", "bn-IN": "riya", "te-IN": "pavithra",
        "ta-IN": "arvind", "mr-IN": "meera", "gu-IN": "meera",
        "kn-IN": "pavithra", "ml-IN": "pavithra",
        "pa-IN": "meera", "od-IN": "meera", "en-IN": "meera",
    }
    tts_payload = {
        "inputs": [answer[:500]],
        "target_language_code": language,
        "speaker": speaker_map.get(language, "meera"),
        "pitch": 0, "pace": 1.0, "loudness": 1.5,
        "speech_sample_rate": 22050,
        "enable_preprocessing": True,
        "model": "bulbul:v1",
    }

    async with httpx.AsyncClient(timeout=30) as client:
        tts_resp = await client.post(
            f"{SARVAM_BASE}/text-to-speech",
            headers={**HEADERS, "Content-Type": "application/json"},
            json=tts_payload,
        )

    if tts_resp.status_code == 200:
        audio_b64_out = tts_resp.json().get("audios", [""])[0]
        results["audio_b64"] = audio_b64_out

    return JSONResponse(results)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
