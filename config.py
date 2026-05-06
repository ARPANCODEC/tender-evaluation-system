# config.py
import os

class Config:
    SECRET_KEY = 'tender-evaluation-system-2025'
    UPLOAD_FOLDER = 'outputs/uploads'
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024
    ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt', 'jpg', 'jpeg', 'png', 'tiff', 'bmp'}
    
    REPORT_DIR = 'outputs/reports'
    AUDIT_DIR = 'outputs/audit_logs'
    
    HIGH_CONFIDENCE = 0.9
    MEDIUM_CONFIDENCE = 0.6
    LOW_CONFIDENCE = 0.6
    
    @staticmethod
    def init_dirs():
        for dir_path in [Config.UPLOAD_FOLDER, Config.REPORT_DIR, Config.AUDIT_DIR]:
            os.makedirs(dir_path, exist_ok=True)

Config.init_dirs()