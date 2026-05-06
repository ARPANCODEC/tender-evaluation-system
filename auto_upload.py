# auto_upload.py
import os
import requests
import glob

BASE_URL = "http://localhost:5000"

# First check if tender is uploaded
print("📄 Checking tender...")
tender_files = glob.glob('mock_data/tender/*.txt')
if tender_files:
    with open(tender_files[0], 'rb') as f:
        response = requests.post(f'{BASE_URL}/tender/upload', files={'tender_file': f})
        print(f"Tender upload: {response.json()}")

# Upload all bidders
bidder_folders = glob.glob('mock_data/bidders/*')

for bidder_path in bidder_folders:
    bidder_name = os.path.basename(bidder_path)
    print(f"\n📦 Uploading {bidder_name}...")
    
    files = []
    for file_path in glob.glob(f'{bidder_path}/*'):
        files.append(('documents', (os.path.basename(file_path), open(file_path, 'rb'))))
    
    response = requests.post(f'{BASE_URL}/bidder/upload', data={'bidder_name': bidder_name}, files=files)
    print(f"  Result: {response.json()}")
    
    for _, file_tuple in files:
        file_tuple[1].close()

print("\n✅ All done! Now go to dashboard and click Run Evaluation.")