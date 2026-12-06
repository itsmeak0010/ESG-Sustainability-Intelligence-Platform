# ESG Sustainability Intelligence Platform
### AI-Powered Multi-Agent ESG Reporting and Analysis System

**Project:** Impactree.ai ESG Assignment  
**Version:** 1.0.0  
**Technology:** Python, FastAPI, React, Vite, AI Multi-Agent Architecture

---

## 1. Project Overview

The ESG Sustainability Intelligence Platform is an AI-powered application designed to analyze corporate sustainability reports and extract meaningful Environmental, Social, and Governance (ESG) information.

The platform uses a multi-agent AI architecture to process PDF documents, map ESG categories, retrieve supporting evidence, analyze sustainability performance, verify extracted values, and generate structured ESG reports.

The main objective is to automate ESG reporting and make sustainability analysis faster, more transparent, and evidence-based.

## 2. Key Features

- **PDF Upload:** Upload company sustainability reports in PDF format.
- **Document Extraction:** Extract text and page-level information from PDF documents.
- **ESG Mapping:** Categorize information into Environmental, Social, and Governance.
- **Ask ESG:** Ask questions about uploaded reports and retrieve relevant evidence.
- **RAG-Based Retrieval:** Retrieve relevant document sections using semantic search.
- **ESG Analysis:** Analyze sustainability reports using AI agents.
- **Compliance Checking:** Identify ESG disclosure gaps and potential compliance issues.
- **Verification:** Verify extracted numerical values.
- **Report Generation:** Generate downloadable ESG analysis PDF reports.
- **Dashboard:** Display document statistics and ESG analysis results.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React.js |
| Frontend Build Tool | Vite |
| Styling | CSS |
| Backend | Python |
| API Framework | FastAPI |
| API Documentation | Swagger UI |
| Document Processing | PDF Extraction |
| AI Architecture | Multi-Agent System |
| Information Retrieval | RAG |
| Data Storage | Local file system |
| Development Environment | VS Code |
| Version Control | Git and GitHub |

## 4. System Architecture

The platform follows a frontend-backend architecture integrated with a multi-agent AI processing workflow.

### Architecture Flow

```text
             USER
               |
               v
       REACT FRONTEND
          (Vite)
               |
               v
         FASTAPI BACKEND
               |
               v
       ORCHESTRATOR AGENT
               |
       +-------+-------+
       |               |
       v               v
    PLANNER          RESEARCH
       |               |
       +-------+-------+
               |
               v
       DOCUMENT PROCESSING
               |
               v
       ESG MAPPING AGENT
               |
               v
          RAG AGENT
               |
               v
       CALCULATION AGENT
               |
               v
       COMPLIANCE AGENT
               |
               v
       VERIFICATION AGENT
               |
               v
       REPORT GENERATION
               |
               v
        FINAL ESG REPORT
```

## 5. Multi-Agent Architecture – 12 Agents

The platform includes the following 12 agents:

| No. | Agent | Responsibility |
|---|---|---|
| 1 | Orchestrator Agent | Coordinates the complete workflow |
| 2 | Planner Agent | Plans analysis tasks |
| 3 | Research Agent | Handles ESG research activities |
| 4 | Web Search Agent | Searches for relevant information |
| 5 | Web Scraping Agent | Extracts information from web sources |
| 6 | Document Extraction Agent | Extracts information from uploaded documents |
| 7 | ESG Mapping Agent | Maps information into E, S and G categories |
| 8 | RAG Agent | Retrieves relevant evidence from documents |
| 9 | Calculation Agent | Handles ESG numerical calculations |
| 10 | Compliance Agent | Performs ESG compliance checks |
| 11 | Verification Agent | Verifies extracted information |
| 12 | Report Generation Agent | Generates final ESG reports |

## 6. Project Structure

```text
ESG_Intelligence_Platform/
│
├── backend/
│   ├── main.py
│   │
│   ├── agents/
│   │   ├── orchestrator.py
│   │   ├── esg_mapping.py
│   │   ├── rag_agent.py
│   │   └── other agent modules
│   │
│   ├── extraction/
│   │   └── pdf_extractor.py
│   │
│   └── reports/
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   │
│   ├── package.json
│   └── index.html
│
├── data/
│   ├── documents/
│   └── reports/
│
├── requirements.txt
├── .gitignore
└── README.md
```

*Note: Update the structure to match the actual files in your repository.*

## 7. Installation and Setup

### Prerequisites

Install the following software:

- Python 3.10 or later (use the version supported by your dependencies).
- Node.js and npm.
- Visual Studio Code.
- Git.

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

```bash
cd ESG_Intelligence_Platform
```

### Step 2: Create Python Virtual Environment

```powershell
python -m venv venv
```

Activate the environment:

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, use the virtual environment's Python executable directly instead.

### Step 3: Install Backend Dependencies

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Ensure that the required dependencies are listed in `requirements.txt`.

### Step 4: Start FastAPI Backend

```powershell
.\venv\Scripts\python.exe -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Backend URL:

```text
http://127.0.0.1:8000
```

API Documentation:

```text
http://127.0.0.1:8000/docs
```

### Step 5: Install Frontend Dependencies

Open another terminal:

```powershell
cd frontend
```

Install dependencies:

```powershell
npm.cmd install
```

### Step 6: Run React Frontend

```powershell
npm.cmd run dev
```

Frontend URL:

```text
http://localhost:5173
```

### Step 7: Build Frontend for Production

```powershell
cd frontend
npm.cmd run build
```

The production files will be generated inside:

```text
frontend/dist/
```

The built frontend can be served through FastAPI when the static-file configuration is enabled.

## 8. API Endpoints

The FastAPI backend provides the following endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Home and application status |
| GET | `/health` | Backend health check |
| GET | `/agents` | Retrieve available agents |
| POST | `/upload-pdf` | Upload and extract PDF |
| POST | `/map-esg` | Map ESG categories |
| POST | `/analyze-esg` | Perform ESG analysis |
| POST | `/ask-esg` | Retrieve evidence for ESG questions |

### API Testing

The endpoints can be tested using Swagger UI:

```text
http://127.0.0.1:8000/docs
```

File upload and question endpoints use multipart/form-data.

## 9. Dataset and Testing Details

### Test Document

The platform was tested using:

**Document:** Infosys ESG Report 2024-25

**Document format:** PDF

**Total pages:** 77

### Sample Processing Results

The following are observed outputs from the development testing session.

| Metric | Observed Result |
|---|---:|
| Total PDF pages | 77 |
| Environmental mapped pages | 29 |
| Social mapped pages | 30 |
| Governance mapped pages | 38 |
| Extracted numerical values | 64 |
| Verified values in analysis | 64 |

A separate compliance run reported 22 verified values and zero unverified values.

These are sample processing results, not independently measured accuracy scores.

## 10. ESG Analysis

The platform analyzes three major ESG categories.

### Environmental (E)

- Renewable energy usage.
- Carbon emissions.
- Energy efficiency.
- Water management.
- Waste reduction.

### Social (S)

- Employee welfare.
- Workplace safety.
- Diversity and inclusion.
- Human rights.
- Community development.

### Governance (G)

- Corporate governance.
- Business ethics.
- Transparency.
- Risk management.
- Regulatory disclosures.

## 11. RAG-Based Question Answering

The RAG module retrieves relevant information from uploaded sustainability reports.

### Workflow

1. User uploads a sustainability report.
2. The document extraction module extracts text.
3. Extracted content is processed into searchable chunks.
4. The user enters an ESG-related question.
5. The RAG module retrieves relevant evidence.
6. Supporting evidence and page references are returned.

Example question:

"What are Infosys' renewable energy initiatives?"

The system returns relevant document evidence, page numbers and retrieval information.

## 12. Environment Variables and Configuration

Create a `.env` file in the project root if external API credentials or configuration variables are required.

Example:

```env
# Add the actual variables required by your project

# Example:
# API_KEY=your_api_key
# MODEL_NAME=your_model_name
```

Do not commit `.env` files, passwords, API keys or other confidential credentials to GitHub.

The frontend API configuration is maintained in:

```text
frontend/src/App.jsx
```

## 13. Dependencies

### Backend

Backend dependencies are maintained in:

```text
requirements.txt
```

Install using:

```powershell
python -m pip install -r requirements.txt
```

### Frontend

Frontend dependencies are maintained in:

```text
frontend/package.json
```

Install using:

```powershell
cd frontend
npm.cmd install
```

## 14. Testing and Performance Evaluation

The platform should be evaluated using the following metrics.

| Evaluation Metric | Purpose | Result |
|---|---|---|
| Extraction Accuracy | Measures PDF text extraction correctness | Not yet benchmarked |
| Auto-fill Accuracy | Measures correctness of extracted ESG fields | Not yet benchmarked |
| Evidence Coverage | Measures relevant evidence retrieval | Not yet benchmarked |
| Validation Pass Rate | Measures successful verification checks | Not yet benchmarked |
| Stress Testing | Evaluates system performance under load | Not yet measured |

### Stress Testing

Recommended testing scenarios:

- Upload multiple PDF documents.
- Process large PDF files.
- Submit multiple ESG questions.
- Test invalid PDF files.
- Test files exceeding the 50 MB limit.
- Test simultaneous API requests.
- Check recovery from failed processing requests.

Record actual test results before publishing performance claims.

## 15. Security and Limitations

- PDF uploads are restricted to a maximum size of 50 MB.
- PDF file extensions and file signatures are validated.
- Uploaded documents are stored locally.
- API access is configured with CORS for the local frontend.
- ESG compliance results are preliminary automated checks.
- Generated reports are not legal certifications.
- The platform's analysis depends on the quality and completeness of source documents.

## 16. Future Enhancements

- Integration with additional ESG reporting frameworks.
- Improved OCR for scanned documents.
- Advanced ESG visualizations.
- Cloud deployment.
- User authentication and role-based access.
- Real-time agent execution monitoring.
- Advanced performance evaluation.
- Improved risk identification and recommendations.

## 17. Conclusion

The ESG Sustainability Intelligence Platform demonstrates how multi-agent AI architecture can automate sustainability report processing, ESG information mapping, evidence retrieval, analysis, verification and report generation.

By integrating React, FastAPI and AI-powered processing modules, the platform provides an interactive solution for understanding corporate sustainability performance.

---

**Developed as part of the Impactree.ai ESG Assignment.**

**Project Name:** ESG Sustainability Intelligence Platform  
**Version:** 1.0.0
