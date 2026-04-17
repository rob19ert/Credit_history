# Credit Report Analyzer (Project "Lox")

An automated system for analyzing credit report PDFs, performing risk assessment (scoring), and providing AI-powered financial advice.

## Project Overview

This project consists of a **FastAPI backend** and a **React frontend**. It allows users to upload credit reports, extracts key financial metrics, anonymizes sensitive data, and uses a machine learning model to calculate a credit score and risk level. Additionally, it integrates with **Ollama (Llama 3)** to provide streaming financial recommendations.

### Core Technologies

*   **Backend:** Python 3.12+, FastAPI, Uvicorn, Pydantic.
*   **Frontend:** React 18, Vite, TailwindCSS, Lucide-React, Recharts.
*   **Data Science & ML:** Scikit-learn, Pandas, NumPy, Joblib.
*   **PDF & OCR:** `pdfplumber` (extraction), `pytesseract` (OCR), `reportlab` (PDF generation).
*   **Privacy:** `presidio-analyzer` & `presidio-anonymizer` for PII protection.
*   **AI:** Ollama (specifically the `llama3` model) for generating advisory text.

### Architecture

1.  **Extraction:** `backend/services/pdf_extractor.py` converts PDF reports into raw text.
2.  **Anonymization:** `backend/services/anonymizer.py` removes PII (names, phones, etc.) using Microsoft Presidio.
3.  **Parsing:** `backend/services/parser.py` uses regex and heuristics to extract credit amounts, scores, and details.
4.  **Scoring:** `backend/services/scorer.py` uses a pre-trained ML model (`backend/ml/scoring_model.joblib`) to predict default probability.
5.  **Analysis:** `backend/services/analyzer.py` performs deep business logic analysis (stop factors, debt load, etc.).
6.  **AI Advice:** `backend/services/llm_advisor.py` streams recommendations from a local Ollama instance (port 11434).
7.  **Reporting:** `backend/services/pdf_generator.py` creates a summary PDF for the user.
8.  **Frontend:** A dashboard that visualizes the parsed data and displays the streaming AI advice.

## Building and Running

### Prerequisites

*   Python 3.12+
*   Node.js & npm
*   [Ollama](https://ollama.com/) (running locally with `llama3` model pulled)
*   Tesseract OCR (for image-based PDFs)

### Backend Setup

1.  Navigate to the `backend/` directory.
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  (Optional) Train the scoring model if `ml/scoring_model.joblib` is missing:
    ```bash
    python ml/ml_trainer.py
    ```
4.  Run the server:
    ```bash
    python main.py
    ```
    The API will be available at `http://localhost:8081`.

### Frontend Setup

1.  Navigate to the `frontend/` directory.
2.  Install dependencies:
    ```bash
    npm install
    ```
3.  Start the development server:
    ```bash
    npm run dev
    ```
    The app will be available at `http://localhost:5173`.

### Testing

Run the full pipeline test to verify the integration of parsing, scoring, and LLM advice:
```bash
python test_pipeline.py
```

## Key Files and Directories

*   `backend/main.py`: Entry point for the FastAPI application and API routes.
*   `backend/services/`: Core business logic for PDF processing and analysis.
*   `backend/ml/`: Machine learning training scripts and the serialized model.
*   `frontend/src/App.jsx`: Main React component managing application state and data fetching.
*   `reports/`: Sample PDF and TXT reports for testing.
*   `TEXT.md`: Contains instructions for the frontend "Windows 2000" aesthetic design.

## Development Conventions

*   **API Design:** All endpoints follow RESTful principles. Streaming is used for LLM responses (`/stream-advice`).
*   **Privacy:** All data must be anonymized via `anonymize_text` before being processed by the LLM.
*   **Styling:** TailwindCSS is used. The project currently targets a Windows 2000 nostalgic aesthetic as per `TEXT.md`.
*   **State Management:** Standard React hooks (`useState`, `useEffect`).
*   **Testing:** New features should be verified using `test_pipeline.py` or equivalent scripts before integration.
