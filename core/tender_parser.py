# core/tender_parser.py
import re

class TenderParser:
    def __init__(self):
        self.criteria = []
    
    def parse_tender(self, tender_text):
        """Extract eligibility criteria from tender document"""
        self.criteria = []
        
        # Extract turnover criterion
        turnover_match = re.search(r'minimum annual turnover of ₹(\d+(?:\.\d+)?)\s*crore', tender_text, re.IGNORECASE)
        if turnover_match:
            self.criteria.append({
                "id": "C001",
                "type": "financial",
                "field": "turnover",
                "operator": ">=",
                "value": float(turnover_match.group(1)),
                "unit": "crore",
                "mandatory": True,
                "description": "Minimum annual turnover requirement"
            })
        
        # Extract projects criterion
        projects_match = re.search(r'at least (\d+)\s+similar projects', tender_text, re.IGNORECASE)
        if projects_match:
            self.criteria.append({
                "id": "C002",
                "type": "technical",
                "field": "similar_projects",
                "operator": ">=",
                "value": int(projects_match.group(1)),
                "mandatory": True,
                "description": "Minimum similar projects required"
            })
        
        # Extract GST criterion
        if re.search(r'GST registration', tender_text, re.IGNORECASE):
            self.criteria.append({
                "id": "C003",
                "type": "compliance",
                "field": "gst",
                "operator": "exists",
                "value": True,
                "mandatory": True,
                "description": "Valid GST registration certificate"
            })
        
        # Extract ISO criterion
        if re.search(r'ISO 9001', tender_text, re.IGNORECASE):
            self.criteria.append({
                "id": "C004",
                "type": "compliance",
                "field": "iso_9001",
                "operator": "exists",
                "value": True,
                "mandatory": True,
                "description": "ISO 9001:2015 certification"
            })
        
        return self.criteria