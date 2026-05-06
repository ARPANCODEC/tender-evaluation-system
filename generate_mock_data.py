# generate_mock_data.py
import os
import random
from datetime import datetime
from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from PIL import Image, ImageDraw, ImageFont
import textwrap

class MockDataGenerator:
    """Generates complete synthetic tender and bidder documents"""
    
    def __init__(self, output_dir='mock_data'):
        self.output_dir = output_dir
        self.bidders = []
        self._setup_directories()
        
    def _setup_directories(self):
        """Create directory structure"""
        os.makedirs(f'{self.output_dir}/tender', exist_ok=True)
        os.makedirs(f'{self.output_dir}/bidders', exist_ok=True)
        
    def generate_tender(self):
        """Generate tender document with eligibility criteria"""
        
        tender_text = """CENTRAL RESERVE POLICE FORCE
DIRECTORATE GENERAL
TENDER NO: CRPF/PROC/DC/2025-26/001

TITLE: Construction of Residential Complex for CRPF Personnel at Greater Noida

SECTION 5: ELIGIBILITY CRITERIA

All bidders must meet the following mandatory eligibility criteria:

5.1 Financial Eligibility
The bidder must have a minimum annual turnover of ₹5 crore (Rupees Five Crore only) in any of the last three financial years. Audited balance sheets or certificate from Chartered Accountant shall be considered as proof.

5.2 Technical Eligibility
The bidder must have completed at least 3 similar projects in the last 5 years. Similar project means construction of residential buildings of minimum area 5000 sq ft or involving contract value of at least ₹2 crore. Completion certificates from the client authority to be submitted.

5.3 Statutory Compliance
The bidder must possess a valid GST registration certificate.
The bidder must possess valid ISO 9001:2015 certification for Quality Management.

5.4 Other Conditions
- All documents must be self-attested
- Joint ventures are not eligible
- Bidder must not be blacklisted by any government agency

SECTION 10: EVALUATION PROCESS

Each bidder's eligibility will be evaluated on a PASS/FAIL basis against each criterion. Partial compliance will be treated as non-compliance.

END OF EXTRACT"""
        
        # Save tender text file
        tender_path = f'{self.output_dir}/tender/tender_crfp_001.txt'
        with open(tender_path, 'w', encoding='utf-8') as f:
            f.write(tender_text)
        
        print(f"✅ Generated tender: {tender_path}")
        return tender_path
    
    def generate_bidders(self):
        """Generate 10 bidders with different outcomes"""
        
        self.bidders = [
            # ELIGIBLE BIDDERS (6)
            {"name": "ABC_Constructions", "turnover": 6.2, "projects": 4, "gst": True, "iso": True, "scan_quality": "good", "verdict": "ELIGIBLE"},
            {"name": "XYZ_Infra", "turnover": 7.5, "projects": 4, "gst": True, "iso": True, "scan_quality": "good", "verdict": "ELIGIBLE"},
            {"name": "Shakti_Builders", "turnover": 5.8, "projects": 3, "gst": True, "iso": True, "scan_quality": "good", "verdict": "ELIGIBLE"},
            {"name": "Shree_Cements", "turnover": 8.2, "projects": 4, "gst": True, "iso": True, "scan_quality": "good", "verdict": "ELIGIBLE"},
            {"name": "Ram_Constructions", "turnover": 5.5, "projects": 3, "gst": True, "iso": True, "scan_quality": "good", "verdict": "ELIGIBLE"},
            {"name": "Urban_Infra", "turnover": 5.35, "projects": 4, "gst": True, "iso": True, "scan_quality": "good", "verdict": "ELIGIBLE"},
            
            # NOT ELIGIBLE BIDDERS (3)
            {"name": "New_Era_Constructions", "turnover": 4.2, "projects": 3, "gst": True, "iso": True, "scan_quality": "good", "verdict": "NOT_ELIGIBLE", "reason": "turnover"},
            {"name": "Classic_Engineers", "turnover": 6.8, "projects": 2, "gst": True, "iso": True, "scan_quality": "good", "verdict": "NOT_ELIGIBLE", "reason": "projects"},
            {"name": "United_Contractors", "turnover": 7.2, "projects": 4, "gst": False, "iso": True, "scan_quality": "good", "verdict": "NOT_ELIGIBLE", "reason": "gst"},
            
            # MANUAL REVIEW BIDDER (1)
            {"name": "Raj_Constructions", "turnover": 5.2, "projects": 4, "gst": True, "iso": True, "scan_quality": "poor", "verdict": "MANUAL_REVIEW", "reason": "blurry_scan"},
        ]
        
        for bidder in self.bidders:
            self._generate_bidder_documents(bidder)
        
        print(f"✅ Generated {len(self.bidders)} bidders")
        return self.bidders
    
    def _generate_bidder_documents(self, bidder):
        """Generate all documents for a single bidder"""
        
        bidder_dir = f'{self.output_dir}/bidders/{bidder["name"]}'
        os.makedirs(bidder_dir, exist_ok=True)
        
        # Generate financial document (turnover)
        self._generate_financial_doc(bidder, bidder_dir)
        
        # Generate experience document (projects)
        self._generate_experience_doc(bidder, bidder_dir)
        
        # Generate GST document
        self._generate_gst_doc(bidder, bidder_dir)
        
        # Generate ISO document
        self._generate_iso_doc(bidder, bidder_dir)
        
        print(f"  📁 {bidder['name']} - {bidder['verdict']}")
    
    def _generate_financial_doc(self, bidder, bidder_dir):
        """Generate financial statement PDF"""
        
        if bidder['scan_quality'] == 'poor':
            # Generate a blurry image for manual review case
            self._generate_blurry_image(bidder_dir, 'turnover_scan.jpg', bidder['turnover'])
        else:
            # Generate clean PDF
            pdf_path = f'{bidder_dir}/financials.pdf'
            c = canvas.Canvas(pdf_path, pagesize=letter)
            
            c.setFont("Helvetica", 16)
            c.drawString(50, 750, f"{bidder['name'].replace('_', ' ')}")
            c.setFont("Helvetica", 12)
            c.drawString(50, 720, "Audited Financial Statement")
            c.drawString(50, 700, f"For the year ending March 31, 2024")
            c.drawString(50, 670, "-" * 60)
            
            turnover_cr = bidder['turnover']
            c.setFont("Helvetica-Bold", 12)
            c.drawString(50, 640, f"Annual Turnover: ₹{turnover_cr} Crore")
            c.drawString(50, 620, f"(Rupees {turnover_cr} Crore only)")
            
            c.setFont("Helvetica", 10)
            c.drawString(50, 580, "This is to certify that the above information is true and correct")
            c.drawString(50, 560, "as per audited books of accounts.")
            c.drawString(50, 530, "Signed,")
            c.drawString(50, 510, "Chartered Accountant")
            c.drawString(50, 490, "Firm Registration No: 012345")
            
            c.save()
    
    def _generate_experience_doc(self, bidder, bidder_dir):
        """Generate experience/projects document"""
        
        doc = Document()
        doc.add_heading(f'{bidder["name"].replace("_", " ")} - Project Experience', 0)
        doc.add_paragraph('List of completed similar projects in last 5 years:')
        
        projects = bidder['projects']
        project_names = ["Sai Residency", "Green Apartments", "Lotus Heights", "Riverdale Complex"]
        
        for i in range(projects):
            p = doc.add_paragraph()
            p.add_run(f"{i+1}. {project_names[i]}").bold = True
            doc.add_paragraph(f"   Value: ₹{random.randint(200, 350)} Lakhs", style='Normal')
            doc.add_paragraph(f"   Completion: 202{random.randint(2,5)}", style='Normal')
            doc.add_paragraph('', style='Normal')
        
        if bidder['verdict'] == 'NOT_ELIGIBLE' and bidder.get('reason') == 'projects':
            doc.add_paragraph("NOTE: Currently working on third project which is 60% complete.")
        
        doc.add_paragraph("All projects completed to client satisfaction.")
        doc.save(f'{bidder_dir}/experience.docx')
    
    def _generate_gst_doc(self, bidder, bidder_dir):
        """Generate GST certificate (PDF or image)"""
        
        gst_numbers = {
            "ABC_Constructions": "09ABCDE1234F1Z5",
            "XYZ_Infra": "09FGHIJ5678K2L6",
            "Shakti_Builders": "09KLMNO9012P3R8",
            "Shree_Cements": "09PQRST1234U5V2",
            "Ram_Constructions": "09UVWXY3456Z7A3",
            "Urban_Infra": "09ZABCD5678E9F4",
            "New_Era_Constructions": "09EFGHI7890J1K7",
            "Classic_Engineers": "09JKLMN1234O5P9",
            "United_Contractors": "",
            "Raj_Constructions": "09PQRST9012U3V1"
        }
        
        if bidder['name'] == "United_Contractors":
            # No GST document - create empty placeholder
            with open(f'{bidder_dir}/gst.txt', 'w') as f:
                f.write("No GST certificate found in submission")
            return
        
        gst_number = gst_numbers.get(bidder['name'], "09ABCDE1234F1Z5")
        
        if bidder['scan_quality'] == 'poor':
            self._generate_blurry_image(bidder_dir, 'gst.jpg', gst_number, doc_type='gst')
        else:
            pdf_path = f'{bidder_dir}/gst.pdf'
            c = canvas.Canvas(pdf_path, pagesize=letter)
            c.setFont("Helvetica-Bold", 16)
            c.drawString(50, 750, "GOODS AND SERVICES TAX CERTIFICATE")
            c.setFont("Helvetica", 12)
            c.drawString(50, 700, f"GSTIN: {gst_number}")
            c.drawString(50, 680, f"Legal Name: {bidder['name'].replace('_', ' ')}")
            c.drawString(50, 660, "Registration Date: 15-Jul-2017")
            c.drawString(50, 640, "Status: Active")
            c.drawString(50, 610, "Valid as of: 31-Mar-2026")
            c.save()
    
    def _generate_iso_doc(self, bidder, bidder_dir):
        """Generate ISO 9001 certificate"""
        
        iso_numbers = {
            "ABC_Constructions": "QMS-ISO/ABC/2024-089",
            "XYZ_Infra": "ISO/XYZ/2023/456",
            "Shakti_Builders": "ISO/SB/2024/123",
            "Shree_Cements": "7890/ISO/2024",
            "Ram_Constructions": "RC/ISO/2024/234",
            "Urban_Infra": "ISO/UI/2345",
            "New_Era_Constructions": "NE/ISO/2024/567",
            "Classic_Engineers": "CE/ISO/2023/111",
            "United_Contractors": "UC/ISO/2024/890",
            "Raj_Constructions": "RC/ISO/2024/567"
        }
        
        iso_number = iso_numbers.get(bidder['name'], "ISO/9001/2024/001")
        
        pdf_path = f'{bidder_dir}/iso.pdf'
        c = canvas.Canvas(pdf_path, pagesize=letter)
        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, 750, "CERTIFICATE OF REGISTRATION")
        c.setFont("Helvetica", 14)
        c.drawString(50, 710, "ISO 9001:2015")
        c.setFont("Helvetica", 12)
        c.drawString(50, 680, f"This certificate is awarded to")
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, 660, f"{bidder['name'].replace('_', ' ')}")
        c.setFont("Helvetica", 12)
        c.drawString(50, 630, f"Certificate Number: {iso_number}")
        c.drawString(50, 610, "Initial Certification Date: 10-May-2022")
        c.drawString(50, 590, "Valid Until: 09-May-2026")
        c.save()
    
    def _generate_blurry_image(self, bidder_dir, filename, value, doc_type='turnover'):
        """Generate a blurry/low-quality image for manual review case"""
        
        img = Image.new('RGB', (800, 600), color='white')
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", 20)
        except:
            font = ImageFont.load_default()
        
        if doc_type == 'turnover':
            draw.text((50, 200), "CHARTERED ACCOUNTANT CERTIFICATE", fill='black', font=font)
            # Make the number blurry by adding random noise
            draw.text((50, 300), f"Annual Turnover: Rs. {value} Crore", fill='gray', font=font)
            draw.text((50, 400), "[Signature smudged - partially illegible]", fill='lightgray', font=font)
        else:
            draw.text((50, 200), "GST CERTIFICATE", fill='black', font=font)
            draw.text((50, 300), f"GSTIN: {value}", fill='gray', font=font)
        
        # Add blur effect (simulate poor quality)
        img = img.resize((400, 300), Image.Resampling.LANCZOS)
        img = img.resize((800, 600), Image.Resampling.LANCZOS)
        
        img.save(f'{bidder_dir}/{filename}')
    
    def generate_all(self):
        """Generate all mock data"""
        print("=" * 50)
        print("Generating Synthetic Mock Data")
        print("=" * 50)
        
        tender_path = self.generate_tender()
        bidders = self.generate_bidders()
        
        print("\n" + "=" * 50)
        print("MOCK DATA GENERATION COMPLETE!")
        print("=" * 50)
        print(f"\n📁 Data Location: {self.output_dir}/")
        print(f"📄 Tender: {self.output_dir}/tender/tender_crfp_001.txt")
        print(f"📦 Bidders: {len(bidders)} bidders in {self.output_dir}/bidders/")
        
        print("\n📊 Expected Results:")
        print("   ✅ ELIGIBLE: 6 bidders")
        print("   ❌ NOT ELIGIBLE: 3 bidders")
        print("   ⚠️ MANUAL REVIEW: 1 bidder")
        
        return tender_path, bidders

if __name__ == "__main__":
    generator = MockDataGenerator()
    generator.generate_all()