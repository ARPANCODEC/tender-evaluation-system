# utils/file_handler.py
import os
import shutil
from werkzeug.utils import secure_filename
from config import Config

class FileHandler:
    
    @staticmethod
    def allowed_file(filename):
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS
    
    @staticmethod
    def save_upload(file, tender_name, bidder_name):
        if not file or not file.filename:
            return None
        
        filename = secure_filename(file.filename)
        upload_dir = os.path.join(Config.UPLOAD_FOLDER, tender_name, bidder_name)
        os.makedirs(upload_dir, exist_ok=True)
        filepath = os.path.join(upload_dir, filename)
        file.save(filepath)
        return filepath
    
    @staticmethod
    def clear_uploads(tender_name=None):
        if tender_name:
            tender_dir = os.path.join(Config.UPLOAD_FOLDER, tender_name)
            if os.path.exists(tender_dir):
                shutil.rmtree(tender_dir)
        else:
            for item in os.listdir(Config.UPLOAD_FOLDER):
                item_path = os.path.join(Config.UPLOAD_FOLDER, item)
                if os.path.isdir(item_path):
                    shutil.rmtree(item_path)
                elif os.path.isfile(item_path):
                    os.remove(item_path)