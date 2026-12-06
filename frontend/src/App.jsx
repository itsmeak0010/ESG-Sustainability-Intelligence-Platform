
import { useState } from "react";
import "./App.css";

const API_URL = "";

function App() {
  const [activePage, setActivePage] = useState("Dashboard");
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadResult, setUploadResult] = useState(null);
  const [error, setError] = useState("");
  const [askFile, setAskFile] = useState(null);
  const [askQuestion, setAskQuestion] = useState("");
  const [asking, setAsking] = useState(false);
  const [askResult, setAskResult] = useState(null);
  const [analysisFile, setAnalysisFile] = useState(null);
  const [analysisQuestion, setAnalysisQuestion] = useState("");
  const [analyzing, setAnalyzing] = useState(false);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [reports, setReports] = useState([]);
  const [reportsLoading, setReportsLoading] = useState(false);
  const [reportsError, setReportsError] = useState("");
  const [complianceData, setComplianceData] = useState(null);
  const [complianceLoading, setComplianceLoading] = useState(false);
  const [complianceError, setComplianceError] = useState("");

  const menu = [
    "Dashboard",
    "Upload Report",
    "Ask ESG",
    "ESG Analysis",
    "Compliance",
    "Reports"
  ];

  const handlePageChange = (page) => {
    setActivePage(page);
    setError("");

    if (page === "Reports") {
      loadReports();
    }

    if (page === "Compliance") {
      loadCompliance();
    }
  };

  const handleFileChange = (event) => {
    const file = event.target.files?.[0];

    setError("");
    setUploadResult(null);

    if (!file) {
      setSelectedFile(null);
      return;
    }

    if (!file.name.toLowerCase().endsWith(".pdf")) {
      setSelectedFile(null);
      setError("Please select a PDF file.");
      return;
    }

    if (file.size > 50 * 1024 * 1024) {
      setSelectedFile(null);
      setError("File size must be below 50 MB.");
      return;
    }

    setSelectedFile(file);
  };

  const handleUpload = async (event) => {
    event.preventDefault();

    if (!selectedFile) {
      setError("Please select a PDF report first.");
      return;
    }

    setUploading(true);
    setError("");
    setUploadResult(null);

    try {
      const formData = new FormData();
      formData.append("file", selectedFile);

      const response = await fetch(`${API_URL}/upload-pdf`, {
        method: "POST",
        body: formData
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(
          result.detail || "PDF upload failed."
        );
      }

      setUploadResult(result);

    } catch (err) {
      setError(
        err.message ||
        "Unable to connect to the backend. Check whether FastAPI is running."
      );
    } finally {
      setUploading(false);
    }
  };

  const handleAskESG = async (event) => {
    event.preventDefault();

    if (!askFile || !askQuestion.trim()) {
      setError("Please select a PDF and enter your question.");
      return;
    }

    setAsking(true);
    setError("");
    setAskResult(null);

    try {
      const formData = new FormData();

      formData.append("file", askFile);
      formData.append("question", askQuestion);

      const response = await fetch(`${API_URL}/ask-esg`, {
        method: "POST",
        body: formData
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(
          result.detail || "Unable to process ESG question."
        );
      }

      setAskResult(result);

    } catch (err) {
      setError(err.message || "Backend connection failed.");
    } finally {
      setAsking(false);
    }
  };

  const handleAnalyzeESG = async (event) => {
    event.preventDefault();

    if (!analysisFile || !analysisQuestion.trim()) {
      setError("Please select a PDF and enter an ESG question.");
      return;
    }

    setAnalyzing(true);
    setError("");
    setAnalysisResult(null);

    try {
      const formData = new FormData();

      formData.append("file", analysisFile);
      formData.append("question", analysisQuestion);

      const response = await fetch(
        `${API_URL}/analyze-esg`,
        {
          method: "POST",
          body: formData
        }
      );

      const result = await response.json();

      if (!response.ok) {
        throw new Error(
          result.detail || "ESG analysis failed."
        );
      }

      setAnalysisResult(result);

    } catch (err) {
      setError(
        err.message || "Unable to connect to backend."
      );
    } finally {
      setAnalyzing(false);
    }
  };

  const loadReports = async () => {
    setReportsLoading(true);
    setReportsError("");

    try {
      const response = await fetch(`${API_URL}/reports`);
      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.detail || "Unable to load reports.");
      }

      setReports(result.reports || []);

    } catch (err) {
      setReportsError(err.message);
    } finally {
      setReportsLoading(false);
    }
  };

  const loadCompliance = async () => {
    setComplianceLoading(true);
    setComplianceError("");

    try {
      const response = await fetch(`${API_URL}/compliance`);
      const result = await response.json();

      if (!response.ok) {
        throw new Error(
          result.detail || "Unable to load compliance results."
        );
      }

      setComplianceData(result);

    } catch (err) {
      setComplianceError(err.message);
    } finally {
      setComplianceLoading(false);
    }
  };

  const renderDashboard = () => (
    <>
      <section className="welcome">
        <h2>Welcome to ESG Intelligence</h2>
        <p>
          Analyze sustainability reports using
          intelligent AI agents.
        </p>
      </section>

      <section className="stats">
        {[
          ["Total Pages", "77"],
          ["Environmental", "29"],
          ["Social", "30"],
          ["Governance", "38"]
        ].map(([label, value]) => (
          <div className="card" key={label}>
            <p>{label}</p>
            <h2>{value}</h2>
          </div>
        ))}
      </section>

      <section className="panel">
        <h2>Platform Features</h2>

        <div className="features">
          {menu.slice(1).map((item) => (
            <button
              key={item}
              onClick={() => handlePageChange(item)}
            >
              <h3>{item}</h3>
              <p>Explore {item.toLowerCase()}</p>
            </button>
          ))}
        </div>
      </section>
    </>
  );

  const renderUploadPage = () => (
    <section className="panel upload-panel">
      <h2>Upload ESG Sustainability Report</h2>

      <p className="upload-description">
        Upload your company's sustainability report in PDF format.
        The AI platform will extract the document content and page details.
      </p>

      <form onSubmit={handleUpload}>
        <div className="upload-area">
          <div className="upload-icon">📄</div>

          <h3>Select Your PDF Report</h3>

          <p>
            Supported format: PDF | Maximum size: 50 MB
          </p>

          <input
            type="file"
            accept=".pdf,application/pdf"
            onChange={handleFileChange}
          />

          {selectedFile && (
            <div className="selected-file">
              <strong>Selected file:</strong>
              <p>{selectedFile.name}</p>
              <small>
                {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB
              </small>
            </div>
          )}
        </div>

        <button
          type="submit"
          className="upload-button"
          disabled={!selectedFile || uploading}
        >
          {uploading ? "Processing PDF..." : "Upload and Extract PDF"}
        </button>
      </form>

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      {uploadResult && (
        <div className="upload-result">
          <h3>PDF Uploaded Successfully!</h3>

          <div className="upload-summary">
            <p>
              <strong>Document:</strong>{" "}
              {uploadResult.original_filename}
            </p>

            <p>
              <strong>Total Pages:</strong>{" "}
              {uploadResult.total_pages}
            </p>

            <p>
              <strong>Extracted Pages:</strong>{" "}
              {uploadResult.extracted_pages?.length || 0}
            </p>

            <p>
              <strong>Status:</strong> {uploadResult.status}
            </p>
          </div>

          {uploadResult.ocr_required && (
            <p className="error-message">
              No selectable text was found. OCR processing may be required.
            </p>
          )}

          <h3>Extracted PDF Content</h3>

          <div className="extracted-content">
            {uploadResult.extracted_pages?.map((page, index) => (
              <div className="extracted-page" key={index}>
                <h4>Page {page.page_number}</h4>
                <p>
                  {page.text || "No text extracted from this page."}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </section>
  );

  const renderAskPage = () => (
    <section className="panel upload-panel">
      <h2>Ask ESG Intelligence</h2>

      <p className="upload-description">
        Upload your sustainability report and ask
        questions about Environmental, Social and Governance performance.
      </p>

      <form onSubmit={handleAskESG}>
        <div className="upload-area">
          <h3>Select ESG PDF Report</h3>

          <input
            type="file"
            accept=".pdf,application/pdf"
            onChange={(e) => {
              setAskFile(e.target.files?.[0] || null);
              setAskResult(null);
              setError("");
            }}
          />

          {askFile && (
            <p>
              Selected: {askFile.name}
            </p>
          )}
        </div>

        <h3>Enter Your ESG Question</h3>

        <textarea
          value={askQuestion}
          onChange={(e) => setAskQuestion(e.target.value)}
          placeholder="Example: What are Infosys renewable energy initiatives?"
          rows={4}
          style={{
            width: "100%",
            padding: "15px",
            marginTop: "12px",
            borderRadius: "8px",
            border: "1px solid #ccc",
            fontSize: "15px",
            resize: "vertical"
          }}
        />

        <button
          type="submit"
          className="upload-button"
          disabled={!askFile || !askQuestion.trim() || asking}
        >
          {asking ? "AI Agents Processing..." : "Submit Question"}
        </button>
      </form>

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      {askResult && (
        <div className="upload-result">
          <h3>ESG Analysis Result</h3>

          <div className="upload-summary">
            <p>
              <strong>Document:</strong> {askResult.document}
            </p>

            <p>
              <strong>Question:</strong> {askResult.question}
            </p>

            <p>
              <strong>Total Chunks:</strong> {askResult.total_chunks}
            </p>

            <p>
              <strong>Retrieved Evidence:</strong> {askResult.retrieved_count}
            </p>
          </div>

          <h3>Supporting Evidence</h3>

          {askResult.evidence?.map((item, index) => (
            <div className="extracted-page" key={index}>
              <h4>
                Evidence {index + 1} – Page {item.page_number}
              </h4>

              <p>{item.text}</p>
            </div>
          ))}
        </div>
      )}
    </section>
  );

  const renderAnalysisPage = () => {
    const result = analysisResult;

    const categories =
      result?.esg_mapping?.category_summary || {};

    const values =
      result?.calculations?.extracted_values || [];

    const evidence =
      result?.rag_retrieval?.evidence || [];

    const compliance = result?.compliance || {};

    const verification = result?.verification || {};

    return (
      <section className="panel upload-panel">
        <h2>ESG Sustainability Analysis</h2>

        <p className="upload-description">
          Analyze your sustainability report using
          AI-powered multi-agent technology.
        </p>

        <form onSubmit={handleAnalyzeESG}>
          <div className="upload-area">
            <h3>Select ESG PDF Report</h3>

            <input
              type="file"
              accept=".pdf,application/pdf"
              onChange={(e) => {
                setAnalysisFile(
                  e.target.files?.[0] || null
                );
                setAnalysisResult(null);
                setError("");
              }}
            />

            {analysisFile && (
              <p>{analysisFile.name}</p>
            )}
          </div>

          <h3>Enter Analysis Question</h3>

          <textarea
            value={analysisQuestion}
            onChange={(e) =>
              setAnalysisQuestion(e.target.value)
            }
            placeholder="Example: What are Infosys renewable energy initiatives?"
            rows={4}
            style={{
              width: "100%",
              padding: "15px",
              marginTop: "12px",
              borderRadius: "8px",
              border: "1px solid #ccc"
            }}
          />

          <button
            type="submit"
            className="upload-button"
            disabled={
              !analysisFile ||
              !analysisQuestion.trim() ||
              analyzing
            }
          >
            {analyzing
              ? "AI Agents Analyzing..."
              : "Start ESG Analysis"}
          </button>
        </form>

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        {result && (
          <div className="upload-result">
            <h2>ESG Analysis Dashboard</h2>

            <div className="stats">
              {[
                [
                  "Total Pages",
                  result.document_extraction?.total_pages ?? 0
                ],
                [
                  "Environmental",
                  categories.Environmental ?? 0
                ],
                [
                  "Social",
                  categories.Social ?? 0
                ],
                [
                  "Governance",
                  categories.Governance ?? 0
                ],
                [
                  "Extracted Values",
                  result.calculations?.total_values_found ?? 0
                ],
                [
                  "Verified Values",
                  verification.verified_count ?? 0
                ]
              ].map(([label, value]) => (
                <div className="card" key={label}>
                  <p>{label}</p>
                  <h2>{value}</h2>
                </div>
              ))}
            </div>

            <h3>ESG Category Analysis</h3>

            {Object.entries(categories).map(
              ([category, count]) => (
                <div key={category} className="extracted-page">
                  <strong>{category}</strong>
                  <h3>{count} mapped items</h3>
                </div>
              )
            )}

            <h3>Verification Results</h3>

            <div className="upload-summary">
              <p>
                Total Checked: {verification.total_checked ?? 0}
              </p>
              <p>
                Verified: {verification.verified_count ?? 0}
              </p>
              <p>
                Unverified: {verification.unverified_count ?? 0}
              </p>
            </div>

            <h3>Compliance Results</h3>

            <div className="upload-summary">
              <p>
                Status: {compliance.status ?? "Not available"}
              </p>
              <p>
                Total Issues: {compliance.total_issues ?? 0}
              </p>
              <p>
                Missing Categories: {
                  compliance.missing_categories?.join(", ")
                  || "None"
                }
              </p>
            </div>

            <h3>Numerical ESG Values</h3>

            {values.map((item, index) => (
              <div className="extracted-page" key={index}>
                <p>
                  Value: {item.value} |
                  Page: {item.page_number}
                </p>
              </div>
            ))}

            <h3>Retrieved Supporting Evidence</h3>

            {evidence.map((item, index) => (
              <div className="extracted-page" key={index}>
                <h4>
                  Evidence {index + 1} -
                  Page {item.page_number}
                </h4>
                <p>{item.text}</p>
              </div>
            ))}
          </div>
        )}
      </section>
    );
  };

  const renderReportsPage = () => (
    <section className="panel reports-panel">
      <h2>Generated ESG Reports</h2>

      <p>
        View and download your AI-generated ESG sustainability reports.
      </p>

      <button
        className="upload-button"
        onClick={loadReports}
        disabled={reportsLoading}
      >
        {reportsLoading ? "Loading..." : "Refresh Reports"}
      </button>

      {reportsError && (
        <div className="error-message">
          {reportsError}
        </div>
      )}

      {reportsLoading ? (
        <p>Loading generated reports...</p>
      ) : reports.length === 0 ? (
        <div className="empty-reports">
          <h3>No Reports Available</h3>
          <p>
            Generate an ESG analysis first to create a PDF report.
          </p>
        </div>
      ) : (
        <div className="reports-list">
          <h3>
            Available Reports ({reports.length})
          </h3>

          {reports.map((report) => (
            <div
              className="report-card"
              key={report.filename}
            >
              <div>
                <h3>📄 {report.filename}</h3>

                <p>Size: {report.size_mb} MB</p>

                <p>
                  Generated:{" "}
                  {new Date(report.created_at).toLocaleString()}
                </p>
              </div>

              <a
                className="download-button"
                href={`${API_URL}/reports/${encodeURIComponent(report.filename)}`}
                download={report.filename}
              >
                Download PDF
              </a>
            </div>
          ))}
        </div>
      )}
    </section>
  );

  const renderCompliancePage = () => {
    const compliance = complianceData?.compliance || {};
    const categories = compliance.category_coverage || {};
    const verification = complianceData?.verification || {};

    return (
      <section className="panel">
        <h2>ESG Compliance Dashboard</h2>

        <p>
          Automated Environmental, Social and Governance
          compliance analysis.
        </p>

        <button
          className="upload-button"
          onClick={loadCompliance}
          disabled={complianceLoading}
        >
          {complianceLoading ? "Loading..." : "Refresh Compliance"}
        </button>

        {complianceError && (
          <div className="error-message">
            {complianceError}
          </div>
        )}

        {complianceLoading && <p>Loading compliance results...</p>}

        {!complianceLoading && complianceData && (
          <>
            <div className="upload-summary">
              <h3>Compliance Status</h3>

              <h2>
                {compliance.status === "success"
                  ? "Analysis Successful"
                  : "Review Required"}
              </h2>

              <p>
                <strong>Document:</strong>{" "}
                {complianceData.document}
              </p>

              <p>
                <strong>Total Issues:</strong>{" "}
                {compliance.total_issues ?? 0}
              </p>

              <p>
                <strong>Verified Values:</strong>{" "}
                {verification.verified_count ?? 0}
              </p>

              <p>
                <strong>Unverified Values:</strong>{" "}
                {verification.unverified_count ?? 0}
              </p>
            </div>

            <h3>ESG Category Coverage</h3>

            <div className="stats">
              {["Environmental", "Social", "Governance"].map(
                (category) => (
                  <div className="card" key={category}>
                    <p>{category}</p>
                    <h2>{categories[category] ?? 0}</h2>
                    <small>Mapped items</small>
                  </div>
                )
              )}
            </div>

            <h3>Missing ESG Categories</h3>

            {(compliance.missing_categories || []).length > 0 ? (
              compliance.missing_categories.map((category) => (
                <div className="error-message" key={category}>
                  Missing: {category}
                </div>
              ))
            ) : (
              <p className="success-message">
                All three ESG categories are covered.
              </p>
            )}

            <h3>Compliance Issues</h3>

            {(compliance.issues || []).length > 0 ? (
              compliance.issues.map((issue, index) => (
                <div className="report-card" key={index}>
                  <div>
                    <h3>{issue.type}</h3>
                    <p>Category: {issue.category}</p>
                    <p>Severity: {issue.severity}</p>
                  </div>
                </div>
              ))
            ) : (
              <div className="success-message">
                No compliance issues detected.
              </div>
            )}

            <p className="compliance-note">
              {compliance.compliance_note}
            </p>
          </>
        )}

        {!complianceLoading &&
          !complianceData &&
          !complianceError && (
            <p>Run ESG Analysis to view compliance results.</p>
          )}
      </section>
    );
  };

  const renderOtherPage = () => (
    <section className="panel">
      <h2>{activePage}</h2>

      <p>
        This module will be connected to the ESG AI agents
        in the upcoming development steps.
      </p>
    </section>
  );

  return (
    <div className="app">
      <aside className="sidebar">
        <h2>ESG Intelligence</h2>
        <p className="subtitle">Sustainability Platform</p>

        <nav>
          {menu.map((item) => (
            <button
              key={item}
              className={activePage === item ? "active" : ""}
              onClick={() => handlePageChange(item)}
            >
              {item}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          AI Powered ESG Platform
        </div>
      </aside>

      <main className="main">
        <header>
          <div>
            <h1>{activePage}</h1>
            <p>ESG Sustainability Intelligence Platform</p>
          </div>

          <div className="profile">Admin</div>
        </header>

        {activePage === "Dashboard" && renderDashboard()}

        {activePage === "Upload Report" && renderUploadPage()}

        {activePage === "Ask ESG" && renderAskPage()}

        {activePage === "ESG Analysis" && renderAnalysisPage()}

        {activePage === "Reports" && renderReportsPage()}

        {activePage === "Compliance" && renderCompliancePage()}

        {![
          "Dashboard",
          "Upload Report",
          "Ask ESG",
          "ESG Analysis",
          "Reports",
          "Compliance"
        ].includes(activePage) &&
          renderOtherPage()}

        <footer>
          ESG Sustainability Intelligence Platform
          <br />
          Powered by AI Multi-Agent Architecture
        </footer>
      </main>
    </div>
  );
}

export default App;
