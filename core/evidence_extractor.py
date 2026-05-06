# core/evidence_extractor.py
import re

class EvidenceExtractor:
    def __init__(self, criteria):
        self.criteria = {c['id']: c for c in criteria}
    
    def extract_for_bidder(self, bidder_id, documents):
        """Extract evidence for all criteria"""
        results = []
        
        for criterion_id, criterion in self.criteria.items():
            if criterion['field'] == 'turnover':
                evidence = self._extract_turnover(bidder_id, documents, criterion)
            elif criterion['field'] == 'similar_projects':
                evidence = self._extract_projects(bidder_id, documents, criterion)
            elif criterion['field'] == 'gst':
                evidence = self._extract_gst(bidder_id, documents, criterion)
            elif criterion['field'] == 'iso_9001':
                evidence = self._extract_iso(bidder_id, documents, criterion)
            else:
                evidence = self._default_extract(bidder_id, documents, criterion)
            
            results.append(evidence)
        
        return results
    
    def _extract_turnover(self, bidder_id, documents, criterion):
        """Extract turnover value from documents"""
        patterns = [
            r'[Tt]urnover.*?[₹Rs\.\s]*(\d+(?:\.\d+)?)\s*[Cc]rore',
            r'[Rr]evenue.*?[₹Rs\.\s]*(\d+(?:\.\d+)?)\s*[Cc]rore',
            r'[Aa]nnual.*?[₹Rs\.\s]*(\d+(?:\.\d+)?)\s*[Cc]rore',
            r'[Tt]urnover.*?(\d+(?:\.\d+)?)\s*[Cc]rore',
        ]
        
        best_value = None
        best_confidence = 0
        best_source = None
        best_match_text = ""
        
        for doc in documents:
            text = doc.get('text', '')
            doc_confidence = doc.get('confidence', 0.5)
            
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    try:
                        value = float(match)
                        confidence = doc_confidence * 0.9
                        if confidence > best_confidence:
                            best_value = value
                            best_confidence = confidence
                            best_source = doc.get('path', 'unknown')
                            best_match_text = str(match)
                    except:
                        continue
        
        required = criterion['value']
        
        if best_value is None:
            return {
                "criterion_id": criterion['id'],
                "criterion_name": criterion['description'],
                "field": "turnover",
                "bidder_id": bidder_id,
                "value_extracted": None,
                "value_display": "Not Found",
                "verdict": "MANUAL_REVIEW",
                "confidence": 0,
                "explanation": f"No turnover information found",
                "source_document": None,
            }
        
        if best_confidence < 0.6:
            return {
                "criterion_id": criterion['id'],
                "criterion_name": criterion['description'],
                "field": "turnover",
                "bidder_id": bidder_id,
                "value_extracted": best_value,
                "value_display": f"₹{best_value} Cr (Low Confidence)",
                "verdict": "MANUAL_REVIEW",
                "confidence": best_confidence,
                "explanation": f"Turnover extracted but low confidence ({best_confidence:.0%}) due to poor quality. Manual verification needed.",
                "source_document": best_source,
            }
        
        if best_value >= required:
            return {
                "criterion_id": criterion['id'],
                "criterion_name": criterion['description'],
                "field": "turnover",
                "bidder_id": bidder_id,
                "value_extracted": best_value,
                "value_display": f"₹{best_value} Cr",
                "verdict": "ELIGIBLE",
                "confidence": best_confidence,
                "explanation": f"Turnover ₹{best_value}Cr meets requirement of ₹{required}Cr",
                "source_document": best_source,
            }
        else:
            return {
                "criterion_id": criterion['id'],
                "criterion_name": criterion['description'],
                "field": "turnover",
                "bidder_id": bidder_id,
                "value_extracted": best_value,
                "value_display": f"₹{best_value} Cr",
                "verdict": "NOT_ELIGIBLE",
                "confidence": best_confidence,
                "explanation": f"Turnover ₹{best_value}Cr does NOT meet requirement of ₹{required}Cr",
                "source_document": best_source,
            }
    
    def _extract_projects(self, bidder_id, documents, criterion):
        """Extract number of projects"""
        patterns = [
            r'(\d+)\s+(?:similar|completed|projects)',
            r'(\d+)\.\s+',
        ]
        
        best_count = 0
        best_confidence = 0
        best_source = None
        
        for doc in documents:
            text = doc.get('text', '')
            doc_confidence = doc.get('confidence', 0.5)
            
            # Count numbered list items
            numbered_items = len(re.findall(r'^\s*\d+\.', text, re.MULTILINE))
            if numbered_items > best_count and numbered_items > 0:
                best_count = numbered_items
                best_confidence = doc_confidence * 0.95
                best_source = doc.get('path', 'unknown')
            
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    try:
                        count = int(match)
                        if count > best_count:
                            best_count = count
                            best_confidence = doc_confidence * 0.85
                            best_source = doc.get('path', 'unknown')
                    except:
                        continue
        
        required = criterion['value']
        
        if best_count == 0:
            return {
                "criterion_id": criterion['id'],
                "criterion_name": criterion['description'],
                "field": "projects",
                "bidder_id": bidder_id,
                "value_extracted": None,
                "value_display": "Not Found",
                "verdict": "MANUAL_REVIEW",
                "confidence": 0,
                "explanation": "No project experience information found",
                "source_document": None,
            }
        
        if best_count >= required:
            return {
                "criterion_id": criterion['id'],
                "criterion_name": criterion['description'],
                "field": "projects",
                "bidder_id": bidder_id,
                "value_extracted": best_count,
                "value_display": f"{best_count} projects",
                "verdict": "ELIGIBLE",
                "confidence": best_confidence,
                "explanation": f"Found {best_count} similar projects, meeting requirement of {required}",
                "source_document": best_source,
            }
        else:
            return {
                "criterion_id": criterion['id'],
                "criterion_name": criterion['description'],
                "field": "projects",
                "bidder_id": bidder_id,
                "value_extracted": best_count,
                "value_display": f"{best_count} projects",
                "verdict": "NOT_ELIGIBLE",
                "confidence": best_confidence,
                "explanation": f"Only {best_count} projects found, requirement is {required}",
                "source_document": best_source,
            }
    
    def _extract_gst(self, bidder_id, documents, criterion):
        """Check for GST registration"""
        gst_patterns = [
            r'GSTIN[:\s]*([A-Z0-9]{15})',
            r'GST\s+(?:certificate|registration)',
            r'\b\d{2}[A-Z]{5}\d{4}[A-Z]{1}\d{1}[Z]{1}[A-Z\d]{1}\b',
        ]
        
        found = False
        best_source = None
        
        for doc in documents:
            text = doc.get('text', '')
            for pattern in gst_patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    found = True
                    best_source = doc.get('path', 'unknown')
                    break
        
        if not found:
            return {
                "criterion_id": criterion['id'],
                "criterion_name": criterion['description'],
                "field": "gst",
                "bidder_id": bidder_id,
                "value_extracted": False,
                "value_display": "Not Found",
                "verdict": "NOT_ELIGIBLE",
                "confidence": 0.9,
                "explanation": "GST registration certificate not found",
                "source_document": None,
            }
        
        return {
            "criterion_id": criterion['id'],
            "criterion_name": criterion['description'],
            "field": "gst",
            "bidder_id": bidder_id,
            "value_extracted": True,
            "value_display": "Found",
            "verdict": "ELIGIBLE",
            "confidence": 0.9,
            "explanation": f"Valid GST registration found in {best_source}",
            "source_document": best_source,
        }
    
    def _extract_iso(self, bidder_id, documents, criterion):
        """Check for ISO 9001 certification"""
        iso_patterns = [
            r'ISO\s*9001[:]?\s*2015',
            r'ISO\s*9001',
            r'ISO.*?certification',
        ]
        
        found = False
        best_source = None
        
        for doc in documents:
            text = doc.get('text', '')
            for pattern in iso_patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    found = True
                    best_source = doc.get('path', 'unknown')
                    break
        
        if not found:
            return {
                "criterion_id": criterion['id'],
                "criterion_name": criterion['description'],
                "field": "iso",
                "bidder_id": bidder_id,
                "value_extracted": False,
                "value_display": "Not Found",
                "verdict": "NOT_ELIGIBLE",
                "confidence": 0.9,
                "explanation": "ISO 9001 certification not found",
                "source_document": None,
            }
        
        return {
            "criterion_id": criterion['id'],
            "criterion_name": criterion['description'],
            "field": "iso",
            "bidder_id": bidder_id,
            "value_extracted": True,
            "value_display": "Found",
            "verdict": "ELIGIBLE",
            "confidence": 0.9,
            "explanation": f"ISO 9001 certification found in {best_source}",
            "source_document": best_source,
        }
    
    def _default_extract(self, bidder_id, documents, criterion):
        return {
            "criterion_id": criterion['id'],
            "criterion_name": criterion.get('description', criterion['field']),
            "field": criterion['field'],
            "bidder_id": bidder_id,
            "value_extracted": None,
            "value_display": "Unknown",
            "verdict": "MANUAL_REVIEW",
            "confidence": 0.5,
            "explanation": f"Manual verification needed",
            "source_document": None,
        }