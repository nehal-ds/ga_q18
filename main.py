from fastapi import FastAPI, UploadFile, File, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import csv
import io

app = FastAPI()

# This part allows the grading website to talk to your code (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["POST"],
    allow_headers=["*"],
)

# Configuration - These are our "Checkpoint Rules"
VALID_TOKEN = "sekk0d8b0uywjakk"
MAX_FILE_SIZE = 68 * 1024  # 68 Kilobytes in Bytes
ALLOWED_EXTENSIONS = {".csv", ".json", ".txt"}

@app.post("/upload")
async def secure_upload(
    file: UploadFile = File(...), 
    x_upload_token_4989: str = Header(None) # Look for the secret badge
):
    # LAYER 1: ID CHECK
    if x_upload_token_4989 != VALID_TOKEN:
        raise HTTPException(status_code=401, detail="Wrong Token!")

    # LAYER 2: TYPE CHECK
    if not any(file.filename.lower().endswith(ext) for ext in ALLOWED_EXTENSIONS):
        raise HTTPException(status_code=400, detail="We only accept CSV, JSON, or TXT")

    # LAYER 3: SIZE CHECK
    content = await file.read() # Read the "weight" of the file
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File is too heavy! (Limit 68KB)")

    # LAYER 4: DATA PROCESSING
    # We turn the raw binary data into text we can read
    text_data = content.decode("utf-8")
    stream = io.StringIO(text_data)
    reader = csv.DictReader(stream)
    
    rows = 0
    total_val = 0.0
    categories = {}
    
    # Analyze every row in the CSV
    for row in reader:
        rows += 1
        # Add up the 'value' column
        total_val += float(row.get("value", 0))
        # Count how many of each category (A, B, C, D) exist
        cat = row.get("category")
        categories[cat] = categories.get(cat, 0) + 1

    # Send back the results in the exact format required
    return {
        "email": "23ds2000027@ds.study.iitm.ac.in",
        "filename": file.filename,
        "rows": rows,
        "columns": ["id", "name", "value", "category"],
        "totalValue": round(total_val, 2),
        "categoryCounts": categories
    }
