# utils/logger.py
import json
import os
from datetime import datetime
from pathlib import Path

class AuditLogger:
    """Audit logging utility for tamper-evident logging"""
    
    def __init__(self, log_dir='outputs/audit_logs'):
        self.log_dir = log_dir
        Path(log_dir).mkdir(parents=True, exist_ok=True)
    
    def log_action(self, action, user, details):
        """Log a system action with timestamp"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "user": user,
            "details": details
        }
        
        log_file = os.path.join(self.log_dir, f"system_log_{datetime.now().strftime('%Y%m%d')}.json")
        
        # Load existing logs
        logs = []
        if os.path.exists(log_file):
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    logs = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                logs = []
        
        logs.append(log_entry)
        
        # Save logs
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(logs, f, indent=2, ensure_ascii=False)
        
        return log_entry
    
    def log_evaluation(self, tender_id, bidder_id, verdict, details):
        """Log evaluation result"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "tender_id": tender_id,
            "bidder_id": bidder_id,
            "verdict": verdict,
            "details": details
        }
        
        log_file = os.path.join(self.log_dir, f"evaluation_log_{datetime.now().strftime('%Y%m%d')}.json")
        
        logs = []
        if os.path.exists(log_file):
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    logs = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                logs = []
        
        logs.append(log_entry)
        
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(logs, f, indent=2, ensure_ascii=False)
        
        return log_entry
    
    def get_logs(self, date=None):
        """Retrieve logs for a specific date"""
        if date:
            log_file = os.path.join(self.log_dir, f"system_log_{date}.json")
        else:
            log_file = os.path.join(self.log_dir, f"system_log_{datetime.now().strftime('%Y%m%d')}.json")
        
        if os.path.exists(log_file):
            with open(log_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []
    
    def get_evaluation_logs(self, date=None):
        """Retrieve evaluation logs for a specific date"""
        if date:
            log_file = os.path.join(self.log_dir, f"evaluation_log_{date}.json")
        else:
            log_file = os.path.join(self.log_dir, f"evaluation_log_{datetime.now().strftime('%Y%m%d')}.json")
        
        if os.path.exists(log_file):
            with open(log_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []
    
    def clear_logs(self, days_old=30):
        """Clear logs older than specified days"""
        import time
        current_time = time.time()
        
        for filename in os.listdir(self.log_dir):
            filepath = os.path.join(self.log_dir, filename)
            if os.path.isfile(filepath):
                file_age = current_time - os.path.getmtime(filepath)
                if file_age > (days_old * 24 * 3600):
                    os.remove(filepath)
                    print(f"Removed old log: {filename}")


# Global logger instance
audit_logger = AuditLogger()


# Convenience functions
def log_tender_upload(user, filename, criteria_count):
    """Log tender upload event"""
    return audit_logger.log_action(
        action="TENDER_UPLOAD",
        user=user,
        details={
            "filename": filename,
            "criteria_extracted": criteria_count
        }
    )


def log_bidder_upload(user, bidder_name, file_count):
    """Log bidder upload event"""
    return audit_logger.log_action(
        action="BIDDER_UPLOAD",
        user=user,
        details={
            "bidder_name": bidder_name,
            "documents_uploaded": file_count
        }
    )


def log_evaluation_run(user, tender_id, results):
    """Log evaluation run event"""
    return audit_logger.log_action(
        action="EVALUATION_RUN",
        user=user,
        details={
            "tender_id": tender_id,
            "total_bidders": results.get('total_bidders', 0),
            "eligible": results.get('eligible', 0),
            "not_eligible": results.get('not_eligible', 0),
            "manual_review": results.get('manual_review', 0)
        }
    )


def log_system_reset(user):
    """Log system reset event"""
    return audit_logger.log_action(
        action="SYSTEM_RESET",
        user=user,
        details={"reset_time": datetime.now().isoformat()}
    )


def get_system_stats():
    """Get system statistics from logs"""
    logs = audit_logger.get_logs()
    
    stats = {
        "total_tender_uploads": sum(1 for log in logs if log.get('action') == 'TENDER_UPLOAD'),
        "total_bidder_uploads": sum(1 for log in logs if log.get('action') == 'BIDDER_UPLOAD'),
        "total_evaluations": sum(1 for log in logs if log.get('action') == 'EVALUATION_RUN'),
        "total_resets": sum(1 for log in logs if log.get('action') == 'SYSTEM_RESET'),
        "last_activity": logs[-1]['timestamp'] if logs else None
    }
    
    return stats
