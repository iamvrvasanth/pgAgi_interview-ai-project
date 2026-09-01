# pgAGi Interview AI

pgAGi is a resume-driven AI technical interview application. A candidate uploads a PDF or DOCX resume, selects a target role, answers ten technical questions, and receives a structured interview report.

The project combines:

- React and Vite for the frontend
- FastAPI for the backend API
- PyMuPDF and `python-docx` for resume text extraction
- Gemini for resume parsing, question generation, and answer evaluation
- Sentence Transformers for embeddings
- ChromaDB for technical knowledge retrieval

This is a working development prototype for interview practice and evaluation assistance. It is not an autonomous hiring decision system.

## How The Application Works

```text
Resume upload
	|
	v
PDF/DOCX text extraction
	|
	v
Gemini creates CandidateProfile
	|
	v
Planner selects the next topic and project
	|
	v
ChromaDB retrieves supporting technical knowledge
	|
	v
Gemini generates a project-grounded question
	|
	v
Candidate submits an answer
	|
	v
Gemini evaluates the answer
	|
	v
After question 10, the backend creates the final report
```

The frontend does not generate questions or scores. It sends user input to the backend, displays the backend response, preserves the `session_id` in the URL, and navigates between the setup, interview, and report pages.

## Project Structure

```text
pgAgi/
├── backend/
│   ├── app/
│   │   ├── api/interview_routes.py       # Active FastAPI routes
│   │   ├── interview/
│   │   │   ├── interview_service.py     # Main workflow orchestration
│   │   │   ├── planner.py                # Ten-question planning sequence
│   │   │   ├── question_generator.py     # Gemini question generation
│   │   │   ├── answer_evaluator.py       # Gemini answer evaluation
│   │   │   ├── result_generator.py       # Final report aggregation
│   │   │   └── session_manager.py        # In-memory session state
│   │   ├── resume/parser.py              # PDF/DOCX extraction and parsing
│   │   ├── models/schemas.py             # CandidateProfile and models
│   │   └── main.py                       # FastAPI app and CORS
│   ├── rag/
│   │   ├── ingest.py                     # Knowledge-base ingestion
│   │   ├── loader.py                     # PDF loading and cleaning
│   │   ├── chunker.py                    # Text chunking
│   │   ├── embeddings.py                 # Sentence Transformer embeddings
│   │   └── vector_store.py               # ChromaDB access
│   └── knowledge_base/ai_ml/             # Technical reference PDFs
├── frontend/
│   ├── src/
│   │   ├── pages/Home.jsx                # Resume setup
│   │   ├── pages/Interview.jsx           # Interview workflow
│   │   ├── pages/Report.jsx              # Final report
│   │   ├── components/                   # Reusable UI components
│   │   └── services/api.js               # Centralized API client
│   ├── Dockerfile                         # Node build + Nginx runtime
│   └── package.json
├── Documents/                             # Architecture/reference documents
└── pgAGi_Gamma_Hiring_Manager_Prompt.txt # Presentation-generation prompt
```

## API Flow

### Start an interview

```text
POST /interview/start
Content-Type: multipart/form-data
```

Form fields:

- `candidate_name`
- `target_role`
- `resume` containing a PDF or DOCX file

The response contains the new `session_id` and question 1.

### Submit an answer

```text
POST /interview/{session_id}/answer
Content-Type: application/json
```

```json
{
  "answer": "The candidate's answer"
}
```

For questions 1 through 9, the response contains the next question. After question 10, the response has `status: "completed"` and includes the final report.

### Reload a session

```text
GET /interview/{session_id}
```

This is used by the frontend when an interview or completed report is refreshed. Sessions currently live in backend memory and are lost when the backend process restarts.

### API documentation

When the backend is running, open:

```text
http://127.0.0.1:8000/docs
```

## Prerequisites

- Python 3.10 or newer
- Docker Desktop, recommended for the frontend because Node/npm may not be installed on Windows
- A Gemini API key
- Internet access on first startup so the Sentence Transformer model can be downloaded if it is not cached

## Backend Setup

Open PowerShell in the project root:

```powershell
cd D:\pgAgi\backend
```

Create or activate the virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\activate
```

Install the declared packages:

```powershell
pip install -r ..\requirements.txt
```

The application also imports these runtime packages. Install them if they are not already available in the environment:

```powershell
pip install google-genai python-dotenv chromadb sentence-transformers
```

Create `backend/.env` locally:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Never commit a real API key. The repository ignores `backend/.env`.

## Knowledge Base

The repository includes technical reference PDFs and an existing local ChromaDB directory may already be present.

If the ChromaDB collection needs to be created or refreshed, run this from the `backend` directory:

```powershell
python -m rag.ingest
```

This loads the knowledge-base PDFs, cleans their text, creates chunks, generates embeddings, and stores them in the `ai_ml_knowledge` ChromaDB collection.

Run ingestion before starting interviews if `chroma_db` is empty. The ingestion and runtime paths are relative to the `backend` directory.

## Start The Backend

From `D:\pgAgi\backend` with the virtual environment active:

```powershell
uvicorn app.main:app --reload
```

The backend runs at:

```text
http://127.0.0.1:8000
```

Keep this terminal running. The first startup may load the embedding model and connect to ChromaDB.

## Start The Frontend With Docker

Open a second PowerShell window:

```powershell
cd D:\pgAgi\frontend
docker build -t pgagi-frontend .
docker run --rm -p 5173:80 pgagi-frontend
```

Open the application:

```text
http://localhost:5173
```

The frontend uses this build-time API setting from `frontend/.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

The frontend Docker image contains only the React application and Nginx. The FastAPI backend must run separately.

## Frontend Development Without Docker

If Node.js and npm are installed locally:

```powershell
cd D:\pgAgi\frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

To validate a production build:

```powershell
npm run build
```

## Complete User Flow

1. Open `http://localhost:5173`.
2. Select a PDF or DOCX resume.
3. Enter the candidate name.
4. Select the target role.
5. Click **Start interview**.
6. The frontend sends the file using `multipart/form-data`.
7. FastAPI extracts the resume text and Gemini creates a validated candidate profile.
8. The planner selects the first topic and the backend generates question 1.
9. Enter an answer and click **Submit answer**.
10. The backend evaluates the answer and returns the next question.
11. Repeat until question 10.
12. The backend returns `status: "completed"` with the report.
13. The frontend navigates to `/report/{session_id}`.
14. Review the overall score, category scores, strengths, improvement areas, and question results.

## Current Engineering Notes

- The interview currently contains ten main questions.
- The planner uses a deterministic topic sequence: Machine Learning, Python, NLP, BERT, Transformers, Deep Learning, RAG, FastAPI, Docker, and AWS.
- Questions are generated by the backend and are not hardcoded in React.
- Resume uploads are limited to 10 MB and processed in memory.
- Sessions are currently stored in memory, so a backend restart removes active sessions.
- Gemini output is used for parsing, question generation, and evaluation; production use would require calibration, auditability, privacy controls, and human review.
- Scanned image-only resumes may require an OCR fallback that is not currently included.

## Troubleshooting

### `ModuleNotFoundError: No module named 'docx'`

Activate the backend virtual environment and run:

```powershell
pip install python-docx
```

### `Form data requires "python-multipart"`

Run:

```powershell
pip install python-multipart
```

### `GEMINI_API_KEY is not configured`

Create `backend/.env` with a valid key, then restart Uvicorn.

### Frontend cannot reach the backend

Confirm both terminals are running, then check:

```text
http://127.0.0.1:8000/
```

The expected response is:

```json
{
  "message": "AI Interview API is running"
}
```

Also confirm that the frontend is opened at `http://localhost:5173` or `http://127.0.0.1:5173`, which are the origins allowed by the backend CORS configuration.

### Resume upload fails

Use a readable PDF or DOCX smaller than 10 MB. Image-only scanned documents may not contain extractable text.

## Presentation Material

The file [pgAGi_Gamma_Hiring_Manager_Prompt.txt](pgAGi_Gamma_Hiring_Manager_Prompt.txt) contains a complete Gamma AI prompt describing the architecture, implementation, API flow, challenges, limitations, roadmap, and hiring-manager presentation structure.