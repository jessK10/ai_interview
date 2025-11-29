🧠 InterVu – AI-Powered Interview Practice Platform

InterVu is an AI-driven interview preparation platform that helps users practice both technical and behavioral interviews using voice interaction, real-time speech recognition, and instant feedback.
Built with Next.js 15, FastAPI, MongoDB, and Speech APIs, it offers personalized mock interviews with automatic question generation and saved interview history.

🚀 Tech Stack
🧩 Frontend

Next.js 15 (App Router)

TypeScript

Tailwind CSS

ShadCN/UI Components

Framer Motion Animations

Next/Image Optimization

Speech Synthesis API (AI interviewer voice)

Web Speech API (Voice recognition)

⚙️ Backend

FastAPI (Python)

MongoDB (Motor Async Driver)

JWT Authentication

Pydantic Schemas

Gemini API (AI question generation)

📁 Project Structure
InterVu/
├── backend/
│   └── app/
│       ├── core/
│       │   ├── config.py          # Environment settings
│       │   ├── security.py        # Hashing, JWT creation/verify
│       ├── db/
│       │   └── mongo.py           # MongoDB connection setup
│       ├── models/
│       │   ├── user.py
│       │   ├── interview.py
│       │   └── models.py
│       ├── routers/
│       │   ├── auth.py            # Register, Login, Profile
│       │   ├── interview.py       # Save & fetch interview history
│       │   └── health.py
│       ├── schemas/
│       │   ├── auth.py
│       │   └── user.py
│       └── main.py                # FastAPI entry point
│
├── frontend/
│   └── intervu/
│       ├── app/
│       │   ├── dashboard/page.tsx        # User dashboard
│       │   ├── interview/start/page.tsx  # Interview form + session
│       │   ├── interview/[id]/page.tsx   # Review past interviews
│       │   └── login, register, layout…
│       ├── components/                   # UI components
│       ├── lib/                          # Auth helpers
│       ├── public/                       # Logos & assets
│       └── tailwind.config.ts
│
├── docker-compose.yml
├── Dockerfile (backend)
└── README.md

🧩 Features
🧠 AI Interview Generation

Dynamically generates interview questions via Gemini API based on:

Role

Experience Level

Type (Technical / Behavioral)

Tech Stack

🎤 Voice Interaction

AI Interviewer speaks questions aloud.

Speech Recognition records user’s spoken answers.

Auto-moves to next question after each answer.

🧑‍💼 User System

Register/Login with JWT authentication.

Secure password hashing with bcrypt.



💾 Interview History

Saves each completed session with:

Role, Level, Tech Stack, Type

Questions and user answers

Timestamp


📊 Dashboard

Displays all past interviews.

Allows users to view details or delete interviews.

Displays available demo interviews.


⚙️ Backend Setup
1. Create Virtual Environment
cd backend
python -m venv venv
source venv/bin/activate    # (on Windows: venv\Scripts\activate)

2. Install Requirements
pip install -r requirements.txt

3. Create .env File

In backend/app/core/config.py or as .env:

MONGO_URI=mongodb://localhost:27017/intervu
MONGO_DB=intervu
SECRET_KEY=supersecretkey
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
GEMINI_API_KEY=your_gemini_key_here

4. Run FastAPI Server
uvicorn app.main:app --reload --port 8000


Server runs at 👉 http://localhost:8000

💻 Frontend Setup
1. Install Dependencies
cd frontend/intervu
npm install

2. Run Development Server
npm run dev


App runs at 👉 http://localhost:3000

🔐 API Routes Overview
Auth
Method	Endpoint	Description
POST	/auth/register	Register new user
POST	/auth/login	Login and get token
GET	/auth/me	Get current logged-in user
Interview
Method	Endpoint	Description
POST	/interview/save	Save completed interview
GET	/interview/history	Get user’s past interviews
GET	/interview/{id}	Fetch single interview by ID
🧠 AI Question Generator (Gemini)

The route /api/vapi/generate in the frontend connects to the Gemini model:

It dynamically creates n questions for a given:

Role (e.g., “Frontend Developer”)

Level (e.g., “Junior”)

Type (e.g., “Technical”)

Tech Stack (e.g., “React, Next.js”)

🗣️ Voice Engine

Uses SpeechSynthesisUtterance for text-to-speech AI interviewer.

Uses webkitSpeechRecognition for speech-to-text answers.

Works best in Google Chrome.
