# I Built a Medical Document Assistant That Speaks 11 Indian Languages — Here's What Surprised Me

A few weeks ago I visited a relative at a government hospital in Warangal. The doctor — overworked, rushed — handed them a prescription and a lab report, said "take these medicines," and moved on. My relative, who speaks Telugu but not English, stared at the paper helplessly.

I counted: nine medicines, none of them labeled in Telugu. A CBC report with 18 values, all in English abbreviations. Zero explanation of what any of it meant.

That evening I built Vaidya AI.

## The Stack I Chose and Why

The problem had three requirements that ruled out every English-first stack I knew:

1. **Input must be voice in Indic languages** — my relative won't type
2. **The app must read handwritten/printed medical documents** — vision is non-negotiable  
3. **Output must be spoken back in the patient's language** — a text answer is useless

I signed up for [Sarvam AI](https://sarvam.ai) and had all three capabilities in a single API.

The pipeline looks like this:

```
Voice question (Telugu/Hindi/Tamil/...)
        ↓ Saarika v2 (Indic STT)
Text question in patient's language
        ↓ Sarvam-M 105B (Vision + LLM)
Plain-language explanation
        ↓ Bulbul v1 (Indic TTS)
Voice answer in patient's language
```

## The Surprising Part

I expected the hard problem to be the vision — reading handwritten prescriptions is notoriously difficult. It turned out Sarvam-M handles that reasonably well.

What genuinely surprised me was the **code-switching in Saarika v2**.

Indian patients don't speak pure Hindi or pure Telugu. They say things like: *"Doctor ne bola HbA1c zyada hai, but Metformin already le raha hoon"* — mixing Hindi, English medical terms, and brand names mid-sentence. Every English-first STT model I tested either mistranscribed the Hindi parts or dropped them entirely.

Saarika v2 just... got it. The transcript came back clean, with medical terminology preserved exactly as spoken.

The second surprise was the TTS. I've heard Indian language TTS that sounds like a robot reading transliterated text. Bulbul v1's Telugu output sounded like my aunt explaining something — natural prosody, correct stress patterns.

## Key Design Decision: Constrained but Clear

I deliberately kept the LLM prompt tight:

```python
SYSTEM_PROMPT = """...
If the document is a PRESCRIPTION: list each medicine with its purpose, 
dose, timing, and duration.
If it's a LAB REPORT: explain what each test measures, the patient's 
value vs normal range, and what it means.
...
Respond in the same language the user asked in.
Keep the response concise — 150-200 words — suitable for being read aloud."""
```

The 150-200 word constraint is deliberate. TTS explanations that go on for 3 minutes lose patients. Medical information needs to be short enough to remember but complete enough to act on.

## What You Could Build Next

Vaidya AI is a starting point. Here's what I think is genuinely worth building:

**A WhatsApp bot** — most Indian patients already have WhatsApp. They could send a photo of their prescription and get a voice note back in their language. The entire backend is three Sarvam API calls.

**An ASHA worker app** — India's 1 million community health workers make home visits. A tablet app where they photograph a patient's documents and get a spoken summary would be transformative.

**A pediatric dose safety checker** — prescriptions for children written at adult doses are a real problem. Add a validation layer on top of the vision output.

The code is at [github.com/YOUR_USERNAME/vaidya-ai](https://github.com). The only thing you need to start is a Sarvam API key (free tier at [dashboard.sarvam.ai](https://dashboard.sarvam.ai)).

India has 1.4 billion people. Most of them don't speak English as a first language. The medical system they navigate is almost entirely in English. That gap is a real problem — and Sarvam's Indic-first stack is the first time I've had the tools to actually close it.

---

*Vaidya AI: [github.com/YOUR_USERNAME/vaidya-ai](https://github.com) · Built with Sarvam AI models*
