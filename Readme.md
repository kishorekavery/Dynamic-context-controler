# Cogxta DC2: AI Chatbot Platform

This project is a comprehensive, multi-tenant AI chatbot platform built with Python and Flask. It provides a robust framework for creating, training, and deploying sophisticated chatbots that can understand user queries, retrieve information from various knowledge sources, and generate intelligent, context-aware responses.

The platform's core is a "Chat Engine" (`ce`) that combines multiple AI techniques, including:
- **Retrieval-Augmented Generation (RAG)** for searching unstructured documents.
- **Structured Q&A** for querying domain-specific knowledge bases.
- **Conversational Schemas** for guided, multi-turn dialogues.
- **Defect Analysis** from a structured knowledge base of issues and resolutions.

## Table of Contents

- Features
- Project Structure
- Setup and Installation
- Usage
  - 1. Training a Bot
  - 2. Running the Application
  - 3. Interacting with the API
- Key Components
- API Endpoints

## Features

*   **Multi-Source Knowledge**: Answers questions using information from PDF documents, structured Q&A files (`.txt`), and pre-defined conversational flows (`.json`).
*   **Retrieval-Augmented Generation (RAG)**: Leverages a FAISS-powered vector index to find relevant passages in documents and uses an LLM to synthesize answers.
*   **Conversational Schemas**: Design complex, multi-turn conversations for tasks like diagnostics, data collection, or guided support.
*   **Bot Management**: A multi-tenant architecture where each bot has its own memory, configuration, and knowledge.
*   **RESTful API**: A Flask-based API for seamless integration with front-end applications. Endpoints for chat, training, and bot administration.
*   **User Authentication**: Simple user signup/signin system.
*   **Dynamic Training**: Bots can be trained or updated with new knowledge via an API endpoint, without restarting the server.
*   **Rich Media Responses**: Capable of including images, videos, and other references in chat responses.

## Project Structure

The project is organized into several key directories:

```
├── chatAI/
│   ├── ce/                     # Core "Chat Engine"
│   │   ├── doc_search/         # RAG document search components (FAISS)
│   │   ├── llm/                # LLM integration utilities
│   │   ├── chat.py             # Main chat logic orchestrator
│   │   ├── botops.py           # Bot creation, indexing, and management
│   │   ├── converse.py         # Handles conversational schemas
│   │   ├── search_docs.py      # Document retrieval logic
│   │   └── search_domain.py    # Q&A retrieval logic
│   │
│   └── va_memory/              # Virtual Assistant Memory
│       ├── accounts/           # User account data
│       ├── memory/             # Per-bot knowledge and session data
│       │   ├── {bot_name}/
│       │   │   ├── config/
│       │   │   ├── converse_data/
│       │   │   ├── sessions/
│       │   │   ├── domain_data.json
│       │   │   └── doc_index.json
│       └── data_input/         # Staging area for training files
│
├── static/
│   ├── defects/                # Images for the defect book
│   └── references/             # General reference images/videos
│
├── templates/                  # HTML templates for the web interface
├── application.py              # Main Flask application file
├── train_bot.py                # Script for local training
├── test_bot.py                 # Script for testing the chat engine directly
└── requirements.txt            # Python dependencies
```

## Setup and Installation

1.  **Clone the Repository**
    ```bash
    git clone <your-repository-url>
    cd <repository-folder>
    ```

2.  **Create a Virtual Environment**
    It's highly recommended to use a virtual environment to manage dependencies.
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    ```

3.  **Install Dependencies**
    Install all the required Python packages.
    ```bash
    pip install -r requirements.txt
    ```

4.  **Download NLTK Data**
    The `ai_nlp.py` module requires NLTK data. Run this command in a Python shell to download it:
    ```python
    import nltk
    nltk.download('all')
    ```

## Usage

### 1. Training a Bot

You can add knowledge to a bot in two primary ways:

**A) Using the Training Script (for local development)**

1.  Place your knowledge files (e.g., `my_faqs.txt`, `my_doc.pdf`, `my_schema.json`) into the `chatAI/training/` directory.
2.  Run the `train_bot.py` script. It will guide you through selecting a bot, a training mode, and defining a domain for the knowledge.
    ```bash
    python chatAI/train_bot.py
    ```

**B) Using the API Endpoint**

Send a `POST` request to the `/ai/upload` endpoint with the file and metadata. This is the preferred method for a deployed application.

### 2. Running the Application

Start the Flask web server.

```bash
python application.py
```

The application will be available at `http://localhost:5002`. You can access the main chat interface by opening this URL in your browser.

### 3. Interacting with the API

You can send `POST` requests to the `/ai/chat` endpoint to get a response from a bot.

**Example Request:**
```json
{
    "query": "How do I reset my password?",
    "userid": "kishore@cogxta.com",
    "bot_name": "test",
    "sessionid": "session_12345",
    "gender": "male",
    "sources": "Trained Schema|Q&A|Documents",
    "api_handler_id": 0
}
```

## Key Components

*   **`application.py`**: The entry point. It handles HTTP requests, manages user sessions, and calls the chat engine.
*   **`chatAI/ce/chat.py`**: The brain of the operation. It preprocesses the user query, orchestrates the search across different knowledge sources (schemas, Q&A, documents), and formats the final response.
*   **`chatAI/ce/botops.py`**: Manages the lifecycle of bots. This includes creating bot-specific memory, indexing new documents (`.pdf`, `.html`), Q&A files (`.txt`), and conversational schemas (`.json`).
*   **`chatAI/ce/converse.py`**: A state machine that manages guided conversations based on JSON schemas. It tracks the conversation stage, validates user input, and handles branching logic.
*   **`chatAI/ce/doc_search/`**: Contains the RAG implementation. `faiss_rag.py` handles the retrieval of relevant document chunks from a FAISS vector index to provide context to the LLM.

## API Endpoints

*   `POST /ai/chat`: The main endpoint for sending a query and getting a response.
*   `POST /ai/upload`: Upload a knowledge file (`.pdf`, `.txt`, `.json`) to train a specific bot.
*   `POST /ai/bots`: Get a list of available bots for a user.
*   `POST /ai/deletebot`: Delete a bot and its associated memory.
*   `POST /ai/signup`, `/ai/signin`, `/ai/reset`: User authentication endpoints.
*   `GET /defectbook`: A specialized interface for defect analysis.

