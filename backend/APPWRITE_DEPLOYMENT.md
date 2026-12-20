# Appwrite Function deployment

The Appwrite Function serves the existing FastAPI `/interview/*` API through `src/main.py`. Its GitHub source root is `appwrite-function-deploy/`, which contains the Python ML runtime dependencies, app code, and prebuilt ChromaDB collection. The PDF files in `backend/knowledge_base/` are only needed by the offline ingestion script and are not part of the deployed runtime bundle.

## New Appwrite project resources

- Project: `pgagi-interview-ai` (`https://sgp.cloud.appwrite.io/v1`)
- Function: `pgagi-interview-api` (`https://pgagi-interview-api.sgp.appwrite.run`)
- TablesDB database: `pgagi_interview_sessions`
- Table: `interview_sessions`
- Required Longtext column: `payload`

The Function uses its per-execution Appwrite key. Its scopes are `rows.read` and `rows.write`; do not add a permanent Appwrite API key. Set these Function variables:

```env
APPWRITE_DATABASE_ID=pgagi_interview_sessions
APPWRITE_SESSIONS_TABLE_ID=interview_sessions
```

Add `GEMINI_API_KEY` as a secret in Appwrite Function variables after rotating any key that was previously exposed. Never commit it or place it in the Site variables.

## Git deployment settings

- Repository: `iamvrvasanth/pgAgi_interview-ai-project`
- Deployment branch: `codex/appwrite-deploy`
- Root directory: `appwrite-function-deploy`
- Runtime: `python-ml-3.11`
- Entrypoint: `src/main.py`
- Build command: `pip install -r requirements.txt`
- Runtime specification: `s-2vcpu-2gb`
- Timeout: 120 seconds

The browser's `VITE_API_BASE_URL` should point to the Function domain before building the frontend for Appwrite Sites. Add the deployed Site domain to the CORS allowlist in `app/main.py` if it does not end in `.appwrite.network`.

## Persistence notes

Each interview session is stored as one TablesDB row keyed by its UUID. The middleware loads the row at the start of each API request and writes it back after the request. Local development, without Appwrite Function variables, continues to use the in-process session manager.

ChromaDB is bundled as a read-only knowledge base because Appwrite Function filesystems are ephemeral. Do not write or update vector records from a running Function.
