# app.py
from flask import Flask, render_template, request, jsonify, session, send_file
import os
import json
from datetime import datetime

from config import Config
from core.tender_parser import TenderParser
from core.document_parser import DocumentParser
from core.evidence_extractor import EvidenceExtractor
from core.rule_engine import RuleEngine
from core.report_generator import ReportGenerator
from utils.file_handler import FileHandler

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = Config.SECRET_KEY

tender_parser = TenderParser()
document_parser = DocumentParser()
rule_engine = RuleEngine()
report_generator = ReportGenerator()
file_handler = FileHandler()

evaluation_state = {
    "tender_criteria": None,
    "tender_text": None,
    "tender_name": None,
    "bidders": {},
    "current_tender_id": None
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/bidders/manage')
def manage_bidders():
    """Bidders upload page"""
    return render_template('bidders_upload.html')

@app.route('/tender/upload', methods=['GET', 'POST'])
def upload_tender():
    if request.method == 'POST':
        file = request.files.get('tender_file')
        
        if not file or not file.filename:
            return jsonify({"error": "No file uploaded"}), 400
        
        if not file_handler.allowed_file(file.filename):
            return jsonify({"error": "File type not allowed"}), 400
        
        filename = file.filename
        tender_dir = os.path.join(Config.UPLOAD_FOLDER, "current_tender")
        os.makedirs(tender_dir, exist_ok=True)
        tender_path = os.path.join(tender_dir, filename)
        file.save(tender_path)
        
        tender_text, confidence, _ = document_parser.parse_document(tender_path)
        criteria = tender_parser.parse_tender(tender_text)
        
        evaluation_state['tender_criteria'] = criteria
        evaluation_state['tender_text'] = tender_text
        evaluation_state['tender_name'] = filename.replace('.', '_')
        evaluation_state['current_tender_id'] = f"TENDER_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        return jsonify({
            "success": True,
            "criteria_count": len(criteria),
            "criteria": criteria
        })
    
    return render_template('tender_upload.html')

@app.route('/bidder/upload', methods=['POST'])
def upload_bidder():
    bidder_name = request.form.get('bidder_name')
    files = request.files.getlist('documents')
    
    if not bidder_name:
        return jsonify({"error": "Bidder name required"}), 400
    
    if not files or len(files) == 0:
        return jsonify({"error": "No files uploaded"}), 400
    
    saved_files = []
    for file in files:
        if file and file.filename:
            filepath = file_handler.save_upload(file, evaluation_state['current_tender_id'], bidder_name)
            if filepath:
                saved_files.append(filepath)
    
    if evaluation_state['current_tender_id'] not in evaluation_state['bidders']:
        evaluation_state['bidders'][evaluation_state['current_tender_id']] = {}
    
    # If bidder already exists, append new files
    if bidder_name in evaluation_state['bidders'][evaluation_state['current_tender_id']]:
        evaluation_state['bidders'][evaluation_state['current_tender_id']][bidder_name].extend(saved_files)
    else:
        evaluation_state['bidders'][evaluation_state['current_tender_id']][bidder_name] = saved_files
    
    return jsonify({
        "success": True,
        "bidder_name": bidder_name,
        "files_uploaded": len(saved_files),
        "total_files": len(evaluation_state['bidders'][evaluation_state['current_tender_id']][bidder_name])
    })

@app.route('/api/bidders/list')
def get_bidders_list():
    """API endpoint to get list of uploaded bidders"""
    current_tender = evaluation_state['current_tender_id']
    bidders_data = evaluation_state['bidders'].get(current_tender, {})
    
    bidders_list = []
    for bidder_name, files in bidders_data.items():
        bidders_list.append({
            "name": bidder_name,
            "document_count": len(files),
            "files": [os.path.basename(f) for f in files]
        })
    
    return jsonify({"bidders": bidders_list})

@app.route('/api/dashboard/status')
def dashboard_status():
    """API endpoint for dashboard stats"""
    current_tender = evaluation_state['current_tender_id']
    bidders_data = evaluation_state['bidders'].get(current_tender, {})
    
    # Check if evaluation has been run (look for report files)
    evaluation_run = False
    if evaluation_state['tender_name'] and os.path.exists(Config.REPORT_DIR):
        for f in os.listdir(Config.REPORT_DIR):
            if evaluation_state['tender_name'] in f:
                evaluation_run = True
                break
    
    return jsonify({
        "total": len(bidders_data),
        "eligible": 0,
        "not_eligible": 0,
        "manual_review": 0,
        "evaluation_run": evaluation_run,
        "message": f"Ready. {len(bidders_data)} bidder(s) uploaded." if len(bidders_data) > 0 else "No bidders uploaded yet."
    })

@app.route('/evaluation/run', methods=['POST'])
def run_evaluation():
    if not evaluation_state['tender_criteria']:
        return jsonify({"error": "No tender uploaded. Please upload a tender first."}), 400
    
    criteria = evaluation_state['tender_criteria']
    current_tender = evaluation_state['current_tender_id']
    bidders_data = evaluation_state['bidders'].get(current_tender, {})
    
    if not bidders_data:
        return jsonify({"error": "No bidders uploaded. Please upload bidder documents first."}), 400
    
    all_results = []
    documents_processed = {}
    
    for bidder_name, files in bidders_data.items():
        print(f"Processing {bidder_name}...")
        documents = []
        
        for file_path in files:
            if not os.path.exists(file_path):
                print(f"  Warning: File not found: {file_path}")
                continue
                
            file_type = file_path.split('.')[-1].lower()
            text, confidence, pages_data = document_parser.parse_document(file_path, file_type)
            documents.append({
                "path": os.path.basename(file_path),
                "full_path": file_path,
                "text": text,
                "confidence": confidence,
                "pages_data": pages_data
            })
            print(f"  Parsed {os.path.basename(file_path)} (confidence: {confidence:.0%})")
        
        evidence_extractor = EvidenceExtractor(criteria)
        evidence_list = evidence_extractor.extract_for_bidder(bidder_name, documents)
        result = rule_engine.evaluate_bidder(evidence_list, criteria)
        result['bidder_id'] = bidder_name
        all_results.append(result)
        documents_processed[bidder_name] = [os.path.basename(f) for f in files]
        
        print(f"  Result: {result['overall_verdict']}")
    
    # Generate audit trail
    audit_trail = report_generator.generate_audit_trail(
        evaluation_state['current_tender_id'],
        all_results,
        documents_processed
    )
    
    # Generate report
    report, json_path, html_path = report_generator.generate_report(
        evaluation_state['tender_name'],
        criteria,
        all_results,
        audit_trail
    )
    
    # Store the HTML report path in session for viewing
    session['last_report'] = html_path
    session['last_report_path'] = html_path
    
    return jsonify({
        "success": True,
        "total_bidders": len(all_results),
        "eligible": len([r for r in all_results if r['overall_verdict'] == "ELIGIBLE"]),
        "not_eligible": len([r for r in all_results if r['overall_verdict'] == "NOT_ELIGIBLE"]),
        "manual_review": len([r for r in all_results if r['overall_verdict'] == "MANUAL_REVIEW"]),
        "report_url": f"/report/latest",
        "results": all_results
    })

@app.route('/report/latest')
def view_latest_report():
    """View the latest generated report"""
    if 'last_report_path' in session and os.path.exists(session['last_report_path']):
        with open(session['last_report_path'], 'r', encoding='utf-8') as f:
            return f.read()
    elif 'last_report' in session and os.path.exists(session['last_report']):
        with open(session['last_report'], 'r', encoding='utf-8') as f:
            return f.read()
    else:
        # Try to find the most recent report
        if os.path.exists(Config.REPORT_DIR):
            reports = [f for f in os.listdir(Config.REPORT_DIR) if f.endswith('.html')]
            if reports:
                latest = max(reports, key=lambda x: os.path.getmtime(os.path.join(Config.REPORT_DIR, x)))
                with open(os.path.join(Config.REPORT_DIR, latest), 'r', encoding='utf-8') as f:
                    return f.read()
        return "<h1>No report found</h1><p>Please run evaluation first.</p>", 404

@app.route('/report/view/<filename>')
def view_report(filename):
    """View a specific report"""
    report_path = os.path.join(Config.REPORT_DIR, filename)
    if os.path.exists(report_path):
        with open(report_path, 'r', encoding='utf-8') as f:
            return f.read()
    return "Report not found", 404

@app.route('/audit/view')
def view_audit():
    """View audit trail page"""
    audit_files = []
    if os.path.exists(Config.AUDIT_DIR):
        for f in os.listdir(Config.AUDIT_DIR):
            if f.endswith('.json'):
                file_path = os.path.join(Config.AUDIT_DIR, f)
                try:
                    with open(file_path, 'r', encoding='utf-8') as file:
                        data = json.load(file)
                        audit_files.append({
                            "file": f,
                            "audit_id": data.get('audit_id'),
                            "generated_at": data.get('generated_at'),
                            "total_entries": data.get('total_entries')
                        })
                except:
                    audit_files.append({
                        "file": f,
                        "audit_id": f.replace('.json', ''),
                        "generated_at": datetime.fromtimestamp(os.path.getmtime(file_path)).isoformat(),
                        "total_entries": "Unknown"
                    })
    
    # Sort by date (newest first)
    audit_files.sort(key=lambda x: x.get('generated_at', ''), reverse=True)
    return render_template('audit_viewer.html', audits=audit_files)

@app.route('/audit_logs/<filename>')
def view_audit_log(filename):
    """View specific audit log JSON"""
    audit_path = os.path.join(Config.AUDIT_DIR, filename)
    if os.path.exists(audit_path):
        with open(audit_path, 'r', encoding='utf-8') as f:
            return jsonify(json.load(f))
    return jsonify({"error": "Audit log not found"}), 404

@app.route('/api/results')
def get_results():
    """API endpoint to get evaluation results"""
    if 'last_report_path' in session:
        return jsonify({"status": "available", "report_ready": True})
    return jsonify({"status": "no_results", "report_ready": False})

@app.route('/reset', methods=['POST'])
def reset_system():
    """Reset the entire system state"""
    evaluation_state['tender_criteria'] = None
    evaluation_state['tender_text'] = None
    evaluation_state['tender_name'] = None
    evaluation_state['bidders'] = {}
    evaluation_state['current_tender_id'] = None
    
    # Clear uploaded files
    file_handler.clear_uploads()
    
    # Clear session
    session.pop('last_report', None)
    session.pop('last_report_path', None)
    
    return jsonify({"success": True, "message": "System reset successfully"})

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "running",
        "tender_uploaded": evaluation_state['tender_criteria'] is not None,
        "bidders_count": len(evaluation_state['bidders'].get(evaluation_state['current_tender_id'], {})),
        "timestamp": datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("=" * 50)
    print("🚀 Tender Evaluation System Starting...")
    print("=" * 50)
    print(f"📁 Upload folder: {Config.UPLOAD_FOLDER}")
    print(f"📁 Report folder: {Config.REPORT_DIR}")
    print(f"📁 Audit folder: {Config.AUDIT_DIR}")
    print("=" * 50)
    print("🌐 Open browser at: http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)