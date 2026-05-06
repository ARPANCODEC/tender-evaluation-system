# core/report_generator.py
import json
import hashlib
from datetime import datetime
import os

class ReportGenerator:
    
    def __init__(self, output_dir='outputs/reports', audit_dir='outputs/audit_logs'):
        self.output_dir = output_dir
        self.audit_dir = audit_dir
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(audit_dir, exist_ok=True)
    
    def generate_report(self, tender_name, criteria, evaluation_results, audit_trail):
        """Generate complete evaluation report"""
        
        eligible = [r for r in evaluation_results if r['overall_verdict'] == "ELIGIBLE"]
        not_eligible = [r for r in evaluation_results if r['overall_verdict'] == "NOT_ELIGIBLE"]
        manual_review = [r for r in evaluation_results if r['overall_verdict'] == "MANUAL_REVIEW"]
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        report = {
            "tender_name": tender_name,
            "generated_at": datetime.now().isoformat(),
            "total_bidders": len(evaluation_results),
            "eligible_count": len(eligible),
            "not_eligible_count": len(not_eligible),
            "manual_review_count": len(manual_review),
            "eligible_bidders": eligible,
            "not_eligible_bidders": not_eligible,
            "manual_review_bidders": manual_review,
        }
        
        json_path = os.path.join(self.output_dir, f"{tender_name}_{timestamp}.json")
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        html_path = os.path.join(self.output_dir, f"{tender_name}_{timestamp}.html")
        html_content = self._generate_html(report)
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return report, json_path, html_path
    
    def _generate_html(self, report):
        """Generate HTML report"""
        
        verdict_colors = {
            "ELIGIBLE": "#28a745",
            "NOT_ELIGIBLE": "#dc3545", 
            "MANUAL_REVIEW": "#ffc107"
        }
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Tender Evaluation Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
                .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 10px; }}
                h1 {{ color: #333; }}
                .summary {{ display: flex; gap: 20px; margin: 20px 0; }}
                .stat {{ flex: 1; text-align: center; padding: 20px; border-radius: 10px; color: white; }}
                .stat-eligible {{ background: #28a745; }}
                .stat-not-eligible {{ background: #dc3545; }}
                .stat-manual {{ background: #ffc107; color: #333; }}
                .stat-number {{ font-size: 36px; font-weight: bold; }}
                .bidder-section {{ margin: 30px 0; }}
                .bidder-card {{ border: 1px solid #ddd; margin: 10px 0; padding: 15px; border-radius: 5px; }}
                .bidder-title {{ font-size: 18px; font-weight: bold; margin-bottom: 10px; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 10px; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background: #f2f2f2; }}
                .verdict-eligible {{ color: #28a745; font-weight: bold; }}
                .verdict-not-eligible {{ color: #dc3545; font-weight: bold; }}
                .verdict-manual {{ color: #ffc107; font-weight: bold; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Tender Evaluation Report</h1>
                <p>Tender: {report['tender_name']}</p>
                <p>Generated: {report['generated_at']}</p>
                
                <div class="summary">
                    <div class="stat stat-eligible">
                        <div class="stat-number">{report['eligible_count']}</div>
                        <div>Eligible</div>
                    </div>
                    <div class="stat stat-not-eligible">
                        <div class="stat-number">{report['not_eligible_count']}</div>
                        <div>Not Eligible</div>
                    </div>
                    <div class="stat stat-manual">
                        <div class="stat-number">{report['manual_review_count']}</div>
                        <div>Manual Review</div>
                    </div>
                </div>
        """
        
        for section, title in [('eligible_bidders', 'Eligible Bidders'), 
                                ('not_eligible_bidders', 'Not Eligible Bidders'),
                                ('manual_review_bidders', 'Manual Review Required')]:
            if report.get(section):
                html += f"""
                <div class="bidder-section">
                    <h2>{title} ({len(report[section])})</h2>
                """
                for bidder in report[section]:
                    verdict_class = f"verdict-{bidder['overall_verdict'].lower().replace('_', '-')}"
                    html += f"""
                    <div class="bidder-card">
                        <div class="bidder-title">{bidder['bidder_id']}</div>
                        <div>Overall: <span class="{verdict_class}">{bidder['overall_verdict']}</span></div>
                        <div>{bidder['summary']}</div>
                        <table>
                            <tr><th>Criterion</th><th>Verdict</th><th>Value</th><th>Explanation</th><th>Source</th></tr>
                    """
                    for criterion in bidder['criterion_results']:
                        v_class = f"verdict-{criterion['verdict'].lower().replace('_', '-')}"
                        html += f"""
                            <tr>
                                <td>{criterion['criterion_name']}</td>
                                <td class="{v_class}">{criterion['verdict']}</td>
                                <td>{criterion.get('value_display', 'N/A')}</td>
                                <td>{criterion['explanation']}</td>
                                <td>{criterion.get('source_document', 'N/A')}</td>
                            </tr>
                        """
                    html += """
                        </table>
                    </div>
                    """
                html += "</div>"
        
        html += """
            </div>
        </body>
        </html>
        """
        
        return html
    
    def generate_audit_trail(self, tender_id, evaluation_results, documents_processed):
        """Generate audit trail with hash chaining"""
        audit_id = f"AUDIT_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        audit_entries = []
        prev_hash = None
        
        for result in evaluation_results:
            entry = {
                "audit_id": audit_id,
                "tender_id": tender_id,
                "bidder_id": result['bidder_id'],
                "timestamp": datetime.now().isoformat(),
                "overall_verdict": result['overall_verdict'],
                "overall_reason": result['overall_reason'],
                "criterion_results": result['criterion_results'],
            }
            
            entry_str = json.dumps(entry, sort_keys=True, default=str)
            if prev_hash:
                entry["prev_hash"] = prev_hash
            entry["hash"] = hashlib.sha256(entry_str.encode()).hexdigest()
            prev_hash = entry["hash"]
            audit_entries.append(entry)
        
        audit_log = {
            "audit_id": audit_id,
            "tender_id": tender_id,
            "generated_at": datetime.now().isoformat(),
            "total_entries": len(audit_entries),
            "entries": audit_entries
        }
        
        audit_path = os.path.join(self.audit_dir, f"{audit_id}.json")
        with open(audit_path, 'w', encoding='utf-8') as f:
            json.dump(audit_log, f, indent=2, ensure_ascii=False)
        
        return audit_log