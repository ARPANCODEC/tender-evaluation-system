# 🏛️ Explainable AI for CRPF Tender Evaluation

An AI-assisted decision support system for government procurement eligibility analysis.

## 📋 Problem Statement

Government organizations like CRPF issue tenders with detailed eligibility criteria. Bidders submit documents in heterogeneous formats (PDF, DOCX, scanned images, mobile photos). Manual evaluation is slow, inconsistent, and hard to audit.

## 🎯 Our Solution

We built an **explainable, auditable AI platform** that:

- ✅ Extracts eligibility criteria from tender documents
- ✅ Parses bidder submissions (any format: PDF, DOCX, JPG, PNG)
- ✅ Uses OCR for scanned documents and mobile photos
- ✅ Produces 3-way verdicts: **Eligible / Not Eligible / Manual Review**
- ✅ Provides criterion-level explanations with source references
- ✅ Generates tamper-evident audit trails for legal compliance

## 🔥 Unique Features

| Feature | Description |
|---------|-------------|
| **3-Way Verdict** | Not binary - explicit manual review path |
| **Confidence Scoring** | Quantifies uncertainty, escalates low confidence |
| **Multi-Format Support** | Typed PDF, scanned PDF, DOCX, mobile photos |
| **Explainability** | Every decision: criterion + document + value + reason |
| **Audit Trail** | SHA256 hash-chained logs for legal compliance |

## 🏗️ Architecture
Frontend (Flask + HTML/CSS/JS)
↓
Document Parser (pdfplumber + EasyOCR + python-docx)
↓
Evidence Extractor (NLP + Regex)
↓
Rule Engine (Deterministic + Confidence-based)
↓
Report Generator + Audit Trail

## 🚀 Quick Start

### Prerequisites

- Python 3.11 or higher
- pip package manager

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/tender-evaluation-system.git
cd tender-evaluation-system

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Generate mock data
python generate_mock_data.py

# 5. Auto-upload all bidders (optional)
python auto_upload.py

# 6. Run the application
python app.py

# 7. Open browser to http://localhost:5000  

📁 Project Structure
├── app.py                 # Main Flask application
├── config.py              # Configuration settings
├── generate_mock_data.py  # Synthetic data generator
├── auto_upload.py         # Auto upload bidders
├── core/                  # Core processing modules
│   ├── document_parser.py # PDF, DOCX, Image parsing
│   ├── evidence_extractor.py # Value extraction
│   └── rule_engine.py     # Decision logic
├── templates/             # HTML templates
├── static/                # CSS/JS assets
├── mock_data/             # Generated test data
└── outputs/               # Reports and audit logs

Technologies Used
Category	Technologies
Backend	Python, Flask
OCR	EasyOCR, Tesseract, OpenCV
PDF Parsing	pdfplumber
Document Processing	python-docx
Frontend	HTML5, CSS3, JavaScript
Audit Trail	SHA256 Hash Chaining

FINAL EXECUTION ORDER
# 1. Open VS Code Terminal
cd "D:\1.AI FOR BHARAT (HACKATHON)\Explainable AI for CRPF Tender Evaluation"

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Generate mock data
python generate_mock_data.py

# 5. Auto upload all bidders
python auto_upload.py

# 6. Run the app
python app.py

# 7. Open browser to http://localhost:5000

# 8. Go to dashboard and click "Run Evaluation"

# 9. View results!