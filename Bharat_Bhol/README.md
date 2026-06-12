# 🩺 Vaidya AI — Medical Document Assistant

> *"Understand your prescriptions and lab reports in your own language"*

**Vaidya AI** is a voice-first medical document assistant that lets Indian patients photograph a prescription or lab report and ask questions about it in their native language — and hear the answer spoken back to them.

Built entirely on **[Sarvam AI](https://sarvam.ai)** models: Indic STT + Vision LLM + Indic TTS.

![Vaidya AI Screenshot](screenshot.png)

## The Problem

India's 1.4 billion people speak 22 official languages, yet medical documents are almost always in English. A construction worker in Telangana, a farmer in Bihar, an elderly woman in Kerala — they receive prescriptions they cannot read, lab reports that frighten them, and discharge summaries they don't understand. This leads to missed doses, medication errors, and unnecessary panic.

## What Vaidya AI Does

1. **Speak** — Patient asks their question in Hindi, Telugu, Tamil, Bengali, or 8 other Indian languages
2. **Show** — Patient photographs their prescription / lab report / discharge summary
3. **Understand** — Sarvam-M (105B) reads the document and explains it in plain language
4. **Listen** — The explanation is spoken back in the patient's language via Sarvam TTS

## Why Sarvam Models

| Capability | Sarvam Model | Why it matters |
|---|---|---|
| Speech-to-Text | **Saarika v2** | Native Indic ASR — handles code-switching, accents, dialectal variation that English-first models fail at |
| Vision + LLM | **Sarvam-M (105B)** | Reads handwritten prescriptions, printed lab reports; reasons in 11 Indian languages |
| Text-to-Speech | **Bulbul v1** | Natural-sounding voices in Hindi, Telugu, Tamil, Bengali — not robotic transliteration |

No other model stack handles this combination. GPT-4 can read the image but cannot speak Telugu back naturally. A generic TTS can produce sounds but not Indic phonemes correctly. Sarvam is the only stack where all three layers work natively.

## Supported Languages

Hindi · Bengali · Telugu · Tamil · Marathi · Gujarati · Kannada · Malayalam · Punjabi · Odia · English (India)

## Quick Start

```bash
git clone https://github.com/YOUR_USERNAME/vaidya-ai
cd vaidya-ai

# Install dependencies
pip install -r requirements.txt

# Set your API key
cp .env.example .env
# Edit .env and add your SARVAM_API_KEY from https://dashboard.sarvam.ai

# Run
python main.py
# Open http://localhost:8000
```

## Architecture

```
Patient Voice (Indic language)
        ↓
   [Saarika v2 STT]          ← Sarvam Speech-to-Text
   Transcribes spoken question
        ↓
   [Sarvam-M 105B + Vision]  ← Flagship LLM with image understanding
   Reads document image
   Generates plain-language explanation
   Responds in patient's language
        ↓
   [Bulbul v1 TTS]           ← Sarvam Text-to-Speech
   Speaks the explanation
        ↓
Patient hears answer in their language
```

## API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `GET /` | GET | Web UI |
| `POST /transcribe` | POST | STT: audio → text (Saarika v2) |
| `POST /analyze` | POST | Vision + LLM: image + question → explanation |
| `POST /speak` | POST | TTS: text → audio in target language (Bulbul v1) |
| `POST /full-pipeline` | POST | Complete voice-in → voice-out pipeline |

## Document Types Supported

- 📋 **Prescriptions** — explains each medicine, dose, timing, warnings
- 🧪 **Lab Reports** — interprets values vs normal ranges in plain language
- 🏥 **Discharge Summaries** — translates medical jargon to everyday language
- 📄 **Any medical document** — open-ended question answering

## Example Use Cases

```python
# Direct API usage
import httpx, base64

with open("prescription.jpg", "rb") as f:
    img_b64 = base64.b64encode(f.read()).decode()

resp = httpx.post("http://localhost:8000/analyze", data={
    "image_b64": img_b64,
    "language": "te-IN",
    "question": "ఈ మందులు ఏమిటి?"  # "What are these medicines?" in Telugu
})
print(resp.json()["answer"])
```

## Project Structure

```
vaidya-ai/
├── main.py          # FastAPI backend — all Sarvam API integrations
├── index.html       # Single-page frontend
├── requirements.txt
├── .env.example     # Copy to .env and add your API key
└── README.md
```

## What You Could Build on Top of This

- **WhatsApp bot** — let patients send prescription photos via WhatsApp and get voice replies
- **ASHA worker app** — community health workers doing door-to-door visits
- **Pharmacy assistant** — explain drug interactions at point of dispensing
- **Pediatric dosage checker** — flag adult doses prescribed for children
- **Insurance claim reader** — explain what's covered in plain language

## Built With

- [Sarvam AI](https://sarvam.ai) — Saarika v2 (STT), Sarvam-M (LLM), Bulbul v1 (TTS)
- FastAPI — Python backend
- Vanilla JS + HTML — zero-dependency frontend

---

*Built by Sanjay Karupothula as part of exploring Sarvam's Indic-first AI stack.*
