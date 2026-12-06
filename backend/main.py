from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from uuid import uuid4
from datetime import datetime

from backend.agents.esg_mapping import map_esg_document
from backend.agents.orchestrator import process_esg_document
from backend.agents.rag_agent import retrieve_evidence
from backend.extraction.pdf_extractor import extract_pdf


app = FastAPI(
    title="ESG Sustainability Intelligence Platform",
    description="AI-powered ESG reporting and analysis system",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "data" / "documents"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

REPORT_DIR = BASE_DIR / "data" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Store the latest ESG analysis result
latest_esg_analysis = None


@app.get("/")
def home():
    index_file = FRONTEND_DIST / "index.html"
    if index_file.is_file():
        return FileResponse(index_file)

    return {
        "message": "Welcome to ESG Sustainability Intelligence Platform",
        "status": "Running Successfully",
        "project": "Impactree.ai ESG Assignment"
    }


@app.get("/health")
def health_check():
    return {
        "status": "Healthy",
        "timestamp": datetime.now().isoformat()
    }


@app.get("/agents")
def get_agents():

    agents = [
        "Orchestrator",
        "Planner",
        "Research",
        "Web Search",
        "Web Scraping",
        "Document Extraction",
        "ESG Mapping",
        "RAG",
        "Calculation",
        "Compliance",
        "Verification",
        "Report Generation"
    ]

    return {
        "total_agents": len(agents),
        "agents": agents
    }


@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):

    # Check file extension
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    # Read uploaded file
    contents = await file.read()

    # Check file size (50 MB limit)
    MAX_FILE_SIZE = 50 * 1024 * 1024

    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must be below 50 MB."
        )

    if not contents.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a valid PDF."
        )

    # Generate a safe unique filename
    saved_name = f"{uuid4().hex}.pdf"
    file_path = UPLOAD_DIR / saved_name

    try:
        # Save document
        file_path.write_bytes(contents)

        # Extract PDF content
        result = extract_pdf(str(file_path))

        return {
            "status": "success",
            "message": "PDF uploaded and processed successfully",
            "original_filename": file.filename,
            "saved_filename": saved_name,
            "total_pages": result["total_pages"],
            "extracted_pages": result["pages"],
            "full_text": result["full_text"],
            "ocr_required": not bool(result["full_text"].strip())
        }

    except Exception as error:
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=400,
            detail=f"PDF processing failed: {str(error)}"
        )


@app.post("/map-esg")
async def map_esg(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    contents = await file.read()

    if len(contents) > 50 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="PDF must be below 50 MB."
        )

    if not contents.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file."
        )

    temp_path = UPLOAD_DIR / f"mapping_{uuid4().hex}.pdf"

    try:
        temp_path.write_bytes(contents)

        extracted_data = extract_pdf(str(temp_path))

        mapped_data = map_esg_document(
            extracted_data["pages"]
        )

        category_summary = {
            "Environmental": 0,
            "Social": 0,
            "Governance": 0
        }

        for item in mapped_data:
            category_summary[item["category"]] += 1

        return {
            "status": "success",
            "document": file.filename,
            "total_pages": extracted_data["total_pages"],
            "total_mapped_pages": len(
                set(item["page_number"] for item in mapped_data)
            ),
            "category_summary": category_summary,
            "mapped_results": mapped_data
        }

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=f"ESG mapping failed: {str(error)}"
        )

    finally:
        temp_path.unlink(missing_ok=True)


@app.post("/analyze-esg")
async def analyze_esg(
    file: UploadFile = File(...),
    question: str = Form(...)
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    if not question.strip():
        raise HTTPException(
            status_code=400,
            detail="Please enter an ESG question."
        )

    contents = await file.read()

    if len(contents) > 50 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="PDF must be below 50 MB."
        )

    if not contents.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file."
        )

    temp_path = UPLOAD_DIR / f"analysis_{uuid4().hex}.pdf"

    try:
        temp_path.write_bytes(contents)

        global latest_esg_analysis

        result = process_esg_document(
            str(temp_path),
            question
        )

        latest_esg_analysis = result

        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"ESG analysis failed: {str(error)}"
        )

    finally:
        temp_path.unlink(missing_ok=True)


@app.post("/ask-esg")
async def ask_esg_question(
    file: UploadFile = File(...),
    question: str = Form(...)
):

    # Validate PDF filename
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    # Validate question
    if not question.strip():
        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    # Read uploaded PDF
    contents = await file.read()

    if len(contents) > 50 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="PDF must be below 50 MB."
        )

    if not contents.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file."
        )

    # Create temporary PDF
    temp_path = UPLOAD_DIR / f"rag_{uuid4().hex}.pdf"

    try:
        temp_path.write_bytes(contents)

        # Retrieve relevant evidence
        result = retrieve_evidence(
            str(temp_path),
            question
        )

        return {
            "status": "success",
            "document": file.filename,
            "question": result["question"],
            "total_chunks": result["total_chunks"],
            "retrieved_count": result["retrieved_count"],
            "evidence": result["evidence"]
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"RAG retrieval failed: {str(error)}"
        )

    finally:
        temp_path.unlink(missing_ok=True)


@app.get("/reports")
def get_reports():
    """Return all generated ESG PDF reports."""

    reports = []

    for pdf_file in REPORT_DIR.glob("*.pdf"):
        reports.append({
            "filename": pdf_file.name,
            "size_mb": round(
                pdf_file.stat().st_size / (1024 * 1024), 2
            ),
            "created_at": datetime.fromtimestamp(
                pdf_file.stat().st_mtime
            ).isoformat()
        })

    reports.sort(
        key=lambda item: item["created_at"],
        reverse=True
    )

    return {
        "status": "success",
        "total_reports": len(reports),
        "reports": reports
    }


@app.get("/reports/{filename}")
def download_report(filename: str):
    """Download a generated ESG PDF report."""

    if Path(filename).name != filename or not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Invalid report filename."
        )

    file_path = REPORT_DIR / filename

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Report not found."
        )

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=filename
    )


@app.get("/compliance")
def get_compliance():

    if latest_esg_analysis is None:
        raise HTTPException(
            status_code=404,
            detail="Please run ESG Analysis first."
        )

    compliance = latest_esg_analysis.get(
        "compliance", {}
    )

    mapping = latest_esg_analysis.get(
        "esg_mapping", {}
    )

    return {
        "status": "success",
        "document": latest_esg_analysis.get("document"),
        "compliance": compliance,
        "category_summary": mapping.get(
            "category_summary", {}
        ),
        "total_mapped_pages": mapping.get(
            "total_mapped_pages", 0
        ),
        "verification": latest_esg_analysis.get(
            "verification", {}
        )
    }


# Serve the built React frontend
FRONTEND_DIST = BASE_DIR / "frontend" / "dist"

if FRONTEND_DIST.exists():
    app.mount(
        "/assets",
        StaticFiles(directory=FRONTEND_DIST / "assets"),
        name="assets"
    )

    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        frontend_root = FRONTEND_DIST.resolve()
        requested_file = (FRONTEND_DIST / full_path).resolve()

        try:
            requested_file.relative_to(frontend_root)
        except ValueError:
            raise HTTPException(
                status_code=404,
                detail="Frontend asset not found."
            )

        if requested_file.is_file():
            return FileResponse(requested_file)

        index_file = frontend_root / "index.html"
        if index_file.is_file():
            return FileResponse(index_file)

        raise HTTPException(
            status_code=404,
            detail="Frontend build not found."
        )
