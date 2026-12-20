import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Header, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.agents.workflow import run_research_workflow
from app.services.document_loader import extract_document_text
from app.services.history import initialize_history_db, save_history, get_history, delete_history, create_session, get_sessions

load_dotenv()

app = FastAPI(
    title="SYNTHORA",
    description="Autonomous Evidence Intelligence Engine",
    version="0.3.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://synthora-kappa.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event():
    initialize_history_db()


class ResearchRequest(BaseModel):
    question: str = Field(min_length=5, max_length=5000)


@app.get("/")
def root():
    return {
        "name": "SYNTHORA",
        "status": "running",
        "mode": "development",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "SYNTHORA API",
    }


@app.post("/api/research")
async def research(
    question: str = Form(..., min_length=5, max_length=5000),
    source_mode: str = Form("combined"),
    files: list[UploadFile] = File(default=[]),
):
    if not os.getenv("GEMINI_API_KEY"):
        raise HTTPException(
            status_code=500,
            detail="Gemini API key is not configured.",
        )

    if source_mode not in ("web", "documents", "combined"):
        raise HTTPException(status_code=400, detail="Invalid source mode.")

    if len(files) > 5:
        raise HTTPException(status_code=400, detail="Maximum 5 documents allowed.")

    if source_mode == "documents" and not files:
        raise HTTPException(
            status_code=400,
            detail="Upload at least one document for document-only research.",
        )

    uploaded_sources = []

    try:
        for file in files:
            filename = file.filename or "uploaded-document"
            content = await file.read()

            if len(content) > 10 * 1024 * 1024:
                raise HTTPException(
                    status_code=413,
                    detail=f"{filename} exceeds the 10 MB limit.",
                )

            try:
                extracted_text = extract_document_text(filename, content)
            except ValueError as error:
                raise HTTPException(status_code=400, detail=str(error))

            uploaded_sources.append({
                "title": filename,
                "content": extracted_text[:100000],
                "source_type": "uploaded_document",
                "filename": filename,
                "domain": "Uploaded document",
                "score": 1.0,
                "published_date": None,
            })

        return run_research_workflow(
            question,
            source_mode=source_mode,
            uploaded_sources=uploaded_sources,
        )

    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Research workflow failed: {str(error)}",
        )



@app.post("/api/sessions")
def create_research_session(x_device_id: str = Header(...)):
    try:
        return create_session(x_device_id)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.get("/api/sessions")
def read_research_sessions(x_device_id: str = Header(...)):
    try:
        return {"sessions": get_sessions(x_device_id)}
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.get("/api/history")
def read_history(x_device_id: str = Header(...)):
    try:
        return {"history": get_history(x_device_id)}
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.post("/api/history")
def create_history_entry(
    request: dict,
    x_device_id: str = Header(...)
):
    try:
        return save_history(x_device_id, request)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.delete("/api/history/{record_id}")
def remove_history_entry(
    record_id: str,
    x_device_id: str = Header(...)
):
    try:
        deleted = delete_history(x_device_id, record_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="History entry not found.")
        return {"status": "deleted", "id": record_id}
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
