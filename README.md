# AI Document Assistant

A Retrieval-Augmented Generation (RAG) application that enables users to upload PDF documents and ask questions about their content. The application uses hybrid retrieval and reranking to generate context-grounded answers with section and page references.

## Overview

Finding specific information in lengthy PDF documents can be time-consuming. This project addresses that problem by combining document retrieval techniques with Large Language Models (LLMs).

Instead of relying solely on the LLM's general knowledge, the application retrieves relevant information from uploaded documents and uses it as context for answer generation.

## 🎥 Project Demo Video

[Watch Project Demo](https://github.com/user-attachments/assets/7f69ca97-730a-493a-8e5c-cb39b9f03226)

## Features

- **PDF Upload:** Upload PDF documents for processing.
- **Document Management:** View, select, and delete uploaded documents.
- **Structured Chunking:** Preserve document headings and section hierarchy during text splitting.
- **Semantic Search:** Retrieve relevant content using vector embeddings.
- **Hybrid Retrieval:** Combine semantic search and BM25 keyword retrieval using Reciprocal Rank Fusion (RRF).
- **Cross-Encoder Reranking:** Improve the relevance of retrieved results.
- **Context-Grounded Answers:** Generate answers using retrieved document content through the Gemini API.
- **Source References:** Provide section and page references in generated answers.
- **Out-of-Scope Handling:** Return a predefined response when the requested information cannot be found in the uploaded document.

## Tech Stack

| Component | Technology |

| Language | Python |
| Backend | FastAPI |
| PDF Processing | PyMuPDF |
| Embedding Model | Sentence Transformers (`all-MiniLM-L6-v2`) |
| Vector Database | ChromaDB |
| Keyword Retrieval | BM25 |
| Ranking Fusion | Reciprocal Rank Fusion (RRF) |
| Reranking | Cross-Encoder |
| LLM | Gemini API |
| Frontend | HTML, CSS, JavaScript |
| Server | Uvicorn |

## How It Works

The application follows a multi-stage RAG workflow:

1. **Document Processing:** PDF text is extracted using PyMuPDF.
2. **Structured Chunking:** Extracted text is divided into chunks while preserving section information and metadata.
3. **Embedding Generation:** Sentence Transformers converts chunks into vector embeddings.
4. **Storage:** Chunks, embeddings, and metadata are stored in ChromaDB.
5. **Hybrid Retrieval:** Semantic search and BM25 retrieve relevant chunks.
6. **Rank Fusion:** Reciprocal Rank Fusion combines the retrieval results.
7. **Reranking:** A Cross-Encoder reranks the retrieved candidates based on relevance.
8. **Answer Generation:** Relevant context is passed to Gemini to generate a grounded response with source references.

## Project Structure

```text
ai-document-assistant/
│
├── backend/
│   └── app/
│       ├── main.py
│       ├── embedding.py
│       ├── vector_store.py
│       ├── structured_chunking.py
│       ├── bm25_retriever.py
│       ├── rrf.py
│       ├── reranker.py
│       ├── llm.py
│       └── document_manager.py
│
├── frontend/
│   ├── index.html
│   ├── script.js
│   └── style.css
│
├── demo/
│   └── project-demo.mp4
│
├── .gitignore
└── README.md
```

## Running the Project Locally

### Prerequisites

- Python 3.10 or later
- Git
- Gemini API key

### 1. Clone the repository

```bash
git clone https://github.com/Rasika100/ai-document-assistant.git
cd ai-document-assistant
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

Install the Python packages required by the backend.
```bash
pip install -r requirements.txt

### 4. Configure environment variables

Create a `.env` file in the project root and configure your Gemini API key using the environment variable expected by the application.

Do not commit your `.env` file or expose API keys.

### 5. Start the backend

```bash
uvicorn backend.app.main:app --reload
```

The FastAPI backend will run at:

`http://127.0.0.1:8000`

### 6. Start the frontend

Open another terminal:

```bash
cd frontend
python -m http.server 5500
```

Open the application at:

`http://127.0.0.1:5500`

## Future Improvements

- Improved retrieval evaluation and relevance tuning.
- Advanced retrieval strategies.
- Support for additional document formats.
- Improved error handling and application performance.
- Authentication and multi-user document management.

## Note

This is a local prototype. Uploaded document processing and vector storage are handled locally, while retrieved context is sent to the Gemini API for answer generation. Internet connectivity and a valid API key are required for LLM responses.

