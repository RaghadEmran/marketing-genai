# Controlled AI Marketing Content Generator (Text + Image)

This project implements a controlled Generative AI system for producing marketing text and images across multiple platforms.  
The system emphasizes controllability, safety, reproducibility, and evaluation.

## Project Overview
The system allows users to generate marketing content by selecting:
- Target platform (social media, advertisement, email)
- Tone and language (English / Arabic)
- Optional reference documents for grounding (RAG)

Safety and escalation mechanisms are applied when uncertainty or risks are detected.

## Project Structure
- `app/ui/streamlit_app.py` : Streamlit user interface
- `app/main.py` : Main application entry point
- `app/core/` : Prompt templates, generation logic, storage
- `app/rag/` : Ingestion, chunking, embeddings, retrieval, vector store
- `data/` : Local data and logs (ignored in Git)

## Requirements
- Python 3.11+
- Docker & Docker Compose (recommended)

## Environment Variables
Create a `.env` file in the project root with:
```env
OPENAI_API_KEY=your_api_key_here

## System Architecture
The system follows a layered modular architecture:
1. Input Layer (Streamlit UI)
2. Prompt Layer (templates and rule-based constraints)
3. Model Layer (text and image generation models)
4. Retrieval Layer (RAG pipeline for grounding)
5. Safety & Escalation Layer
6. Evaluation & Logging Layer

Escalation points are triggered when required information is missing, retrieval confidence is low, or safety risks are detected.

## Prompt Engineering
The system applies multiple prompt engineering strategies:
- Template-based prompting to enforce structure
- Rule-based constraints to control tone, language, and safety
- Context-grounded prompting using Retrieval-Augmented Generation (RAG)

Prompt templates were refined iteratively based on observed failure cases.

## Evaluation and Reliability
The system was evaluated using structured test cases covering:
- Prompt adherence and tone consistency
- Platform-specific formatting
- Language correctness (English and Arabic)
- Grounding impact and hallucination reduction
- Safety and escalation behavior

Identified failure cases were documented and mitigated through prompt refinement and retrieval enforcement.
