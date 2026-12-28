# ARGUS — AI Agent

**An LLM-powered conversational AI system with contextual dialogue, secure authentication, and document intelligence.**

## Overview

Argus is an AI-powered assistant designed to deliver contextual interactions through Large Language Model (LLM) integration. The application currently focuses on backend development, incorporating AI inference, conversation management, authentication, streaming responses, and document-based question answering.

The system integrates OpenAI's GPT-OSS 120B model through the Groq inference API and uses a modular FastAPI architecture to manage application services and API endpoints.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.12 |
| Backend Framework | FastAPI |
| LLM | OpenAI GPT-OSS 120B |
| LLM Inference Provider | Groq API |
| API Documentation | Swagger UI / OpenAPI |
| Authentication | JWT (JSON Web Tokens) |
| Password Hashing | Bcrypt |
| Token Management | Access Tokens and Refresh Tokens |
| Document Processing | PyPDF, python-docx, openpyxl, python-pptx |
| Semantic Retrieval | Sentence Transformers |
| Embedding Model | all-MiniLM-L6-v2 |
| Similarity Computation | Cosine Similarity |
| Optical Character Recognition | Tesseract OCR |
| Version Control | Git and GitHub |

## Implemented Features

### 1. LLM Integration
- Integration of OpenAI GPT-OSS 120B through Groq's inference API.
- Centralized LLM service for model interaction.
- Context-aware prompt construction.
- Conversation history support during response generation.
- Configurable generation parameters.

### 2. Streaming Response Generation
- Implemented token/chunk-based response streaming.
- Streaming support through FastAPI's `StreamingResponse`.
- Separate endpoints for standard and streaming AI responses.
- Newline-delimited JSON (NDJSON) streaming for conversational responses.

### 3. Authentication and Session Management
- User registration and login.
- Secure password hashing using Bcrypt.
- JWT-based authentication.
- Access token and refresh token generation.
- Refresh token rotation and reuse detection.
- Session validation and inactivity-based expiration.
- Protected API endpoints using FastAPI dependencies.

### 4. Conversation Management
- Creation and management of individual conversations.
- Conversation ownership validation.
- Message storage with user and assistant roles.
- Contextual response generation using previous messages.
- Automatic conversation title generation.
- Conversation retrieval, renaming and deletion.
- Streaming responses within individual conversations.

### 5. Document Processing and Intelligence
- Multi-format document upload and text extraction.
- Supported formats: PDF, TXT, DOCX, XLSX, CSV, PPTX, PNG, JPG and JPEG.
- OCR-based text extraction from supported image formats using Tesseract.
- Local storage of uploaded original documents.
- Semantic document retrieval using Sentence Transformers.
- Text chunking with overlapping segments.
- Cosine-similarity-based retrieval of relevant document chunks.
- Retrieval-Augmented Generation (RAG) for document-based question answering.
- User-specific document access and management.

## Backend Architecture

The backend follows a modular, service-oriented structure that separates API routing, request validation, business logic, authentication and AI processing.

```text
backend/
│
├── config/
│   └── settings.py
│
├── routes/
│   ├── chat.py
│   ├── health.py
│   ├── conversations.py
│   ├── messages.py
│   ├── auth.py
│   └── documents.py
│
├── schemas/
│   ├── chat.py
│   ├── conversation.py
│   └── auth.py
│
├── services/
│   ├── llm_service.py
│   ├── conversation_service.py
│   ├── auth_service.py
│   ├── session_service.py
│   ├── document_service.py
│   ├── document_qa_service.py
│   └── embedding_service.py
│
├── utils/
│   ├── security.py
│   └── token.py
│
├── dependencies/
│   └── auth.py
│
└── storage/
    └── documents/
```

## API Documentation

The backend exposes RESTful API endpoints through FastAPI.

Interactive API documentation is available through Swagger UI:

`http://127.0.0.1:8000/docs`

Implemented API modules include:
- Authentication
- Chat
- Conversations
- Messages
- Document Management
- Health Check

## Current Development Status

Argus is actively under development. The current implementation focuses on backend services, LLM integration, authentication, conversational workflows, streaming and document intelligence.

**Note:** User accounts, sessions, conversation records and document metadata are currently maintained in application memory. PostgreSQL persistence and frontend integration have not yet been implemented.

## Project Repository

[Argus.AI-Agent — GitHub](https://github.com/prajeetgodse-stack/Argus.AI-Agent)
