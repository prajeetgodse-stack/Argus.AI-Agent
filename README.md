# ARGUS — AI Agent

**An intelligent, conversational AI assistant powered by Large Language Models.**

Argus is an AI agent application designed to provide contextual conversations, document understanding and intelligent question answering. The project aims to build a complete AI assistant with a dedicated backend, database and interactive frontend.

## Project Overview

Argus uses an existing Large Language Model through the Groq API to generate intelligent responses. The backend is being developed using Python and FastAPI, with a React-based frontend and PostgreSQL database planned.

The long-term goal is to develop a capable AI assistant with conversational memory, document intelligence, secure user authentication and a user-friendly interface.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| AI Model | OpenAI GPT-OSS 120B |
| AI Inference | Groq API |
| Authentication | JWT |
| Password Security | Bcrypt |
| Document Processing | PyPDF, python-docx, openpyxl, python-pptx |
| Semantic Search | Sentence Transformers |
| OCR | Tesseract |
| Database | PostgreSQL (planned) |
| Frontend | React (planned) |

## Features

### Implemented
- AI-powered conversational responses.
- Integration with GPT-OSS 120B through Groq.
- JWT-based user authentication.
- Access and refresh token handling.
- User-specific conversation management.
- Conversation history and contextual responses.
- Streaming AI response endpoints.
- Document upload and text extraction.
- Document-based question answering using semantic search.
- User-specific document access and management.
- Local document file storage.

### Planned
- PostgreSQL database integration.
- React-based interactive frontend.
- Persistent conversation and document storage.
- Improved long-term conversational memory.
- Enhanced document retrieval and processing.
- Complete frontend and backend integration.
- Deployment and production optimization.

## Project Structure

```text
New_project/
│
├── backend/
│   ├── config/
│   ├── routes/
│   ├── schemas/
│   ├── services/
│   ├── utils/
│   ├── dependencies/
│   └── storage/
│
├── main.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/prajeetgodse-stack/Argus.AI-Agent.git
cd Argus.AI-Agent
```

### 2. Create a virtual environment

Python 3.12 is recommended.

```bash
py -3.12 -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
```

Never commit your `.env` file or expose your API keys.

### 5. Run the application

```bash
python -m uvicorn main:app
```

### 6. Open API documentation

Visit:

http://127.0.0.1:8000/docs

## Development Status

Argus is actively under development. Backend functionality is being implemented first, followed by database integration, frontend development, testing and deployment.

## Vision

The vision behind Argus is to create a versatile AI assistant that can understand context, interact naturally, work with user-provided documents and provide intelligent assistance through a complete application.

---

**Project:** Argus — AI Agent  
**Repository:** [Argus.AI-Agent](https://github.com/prajeetgodse-stack/Argus.AI-Agent)
