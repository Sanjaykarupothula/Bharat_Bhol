# Vaidya AI — Demo Video Script (3–5 min)

## 0:00–0:45 — On Camera Introduction
"Hey, I'm Sanjay Karupothula, a CS student at SR University in Warangal, Telangana.

I want to show you something I built called Vaidya AI — a medical document assistant for Indian patients.

Here's the problem it solves: Most Indian patients receive prescriptions and lab reports in English — a language they can't read. They leave the hospital confused, sometimes taking the wrong dose, sometimes stopping medicines too early. I've seen this in my own family.

Vaidya AI lets you photograph your prescription or lab report, ask a question in your own language — Hindi, Telugu, Tamil, whatever you speak — and hear the answer spoken back to you. No English required.

It's built entirely on Sarvam AI's models — India's own AI stack with native support for 11 Indian languages."

## 0:45–1:30 — Show the UI
"Let me show you the app."

[Show browser at localhost:8000]

"You can see four steps here. First, choose your language — I'll pick Telugu. Second, upload your document."

[Upload a sample prescription image — use tests/sample_prescription.jpg]

"I'll use a real prescription. Now I'll ask my question by voice."

[Press microphone, say in Telugu: "ఈ మందులు ఏమిటి, వాటిని ఎప్పుడు తీసుకోవాలి?" — "What are these medicines and when should I take them?"]

"You can see it transcribed my Telugu question correctly — including the medical terms."

## 1:30–2:30 — Show the Analysis
[Click Analyze with Sarvam AI]

"Now watch the pipeline light up — STT processed my voice, the vision model reads the prescription, Sarvam-M generates the explanation, and Bulbul converts it to speech."

[Wait for result — show the Telugu explanation appearing]

"Here's the explanation in Telugu — plain language, no jargon. And it's already playing the audio answer."

[Audio plays — show the patient-friendly explanation]

## 2:30–3:30 — Why Sarvam Models Specifically
"Let me show you what makes Sarvam different."

[Switch to Hindi, upload a lab report, ask: "मेरी CBC रिपोर्ट में क्या problem है?" — code-switching]

"Watch what happens with Saarika v2 — my question mixed Hindi and English medical terms. Most ASR models butcher this. Saarika handled it perfectly."

[Show transcript]

"The Telugu TTS — Bulbul v1 — sounds natural, not robotic. That matters when you're trying to make a frightened patient feel understood."

## 3:30–4:00 — Wrap Up
"The code is on GitHub — clean, 300 lines of Python, three Sarvam API endpoints.

If you want to build on this — a WhatsApp bot, an ASHA worker app, a pharmacy assistant — the stack is ready. Get your free Sarvam API key at dashboard.sarvam.ai.

India has 1.4 billion people. The medical system they navigate is in English. That's the problem. This is the stack that can fix it."

## TWEET/LINKEDIN COPY

Built Vaidya AI — a medical document assistant for Indian patients 🇮🇳🩺

Problem: Prescriptions & lab reports in English, patients who speak Telugu/Hindi/Tamil

Solution: Photo your document → ask in your language → hear the explanation in your language

Stack: @SarvamAI Saarika v2 (Indic STT) + Sarvam-M 105B (Vision LLM) + Bulbul v1 (Indic TTS)

The code-switching in Saarika blew me away — real patients don't speak pure Hindi, they mix languages mid-sentence. It just works.

GitHub: [link] | Demo: [video link]

#SarvamAI #IndicAI #HealthTech #OpenSource
