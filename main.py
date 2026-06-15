from fastapi import FastAPI, UploadFile, File, Form, Depends, Request, Header, HTTPException
from typing import List, Optional
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
import shutil
import os
import json
import hashlib
import secrets

import models
from database import engine, SessionLocal
from pdf_parser import parse_invoice
from report_generator import generate_batch_excel, generate_batch_pdf
from pydantic import BaseModel
from typing import List

class BatchRequest(BaseModel):
    invoice_ids: List[int]

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

os.makedirs("static", exist_ok=True)
os.makedirs("uploads", exist_ok=True)
os.makedirs("outputs", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# ---- Kimlik Doğrulama (Authentication) ----
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD_HASH = hashlib.sha256("admin123".encode()).hexdigest()
active_sessions = {}  # token -> username

def verify_token(authorization: Optional[str] = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Yetkisiz erişim")
    token = authorization.split(" ")[1]
    if token not in active_sessions:
        raise HTTPException(status_code=401, detail="Geçersiz veya süresi dolmuş oturum")
    return active_sessions[token]

@app.post("/api/login")
async def login(request: Request):
    data = await request.json()
    username = data.get("username", "")
    password = data.get("password", "")
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    if username == ADMIN_USERNAME and password_hash == ADMIN_PASSWORD_HASH:
        token = secrets.token_hex(32)
        active_sessions[token] = username
        return {"status": "success", "token": token, "message": "Giriş başarılı"}
    return JSONResponse(status_code=401, content={"status": "error", "message": "Kullanıcı adı veya şifre hatalı"})

@app.post("/api/logout")
async def logout(authorization: Optional[str] = Header(None)):
    if authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ")[1]
        active_sessions.pop(token, None)
    return {"status": "success", "message": "Çıkış yapıldı"}

@app.get("/api/auth-check")
async def auth_check(user: str = Depends(verify_token)):
    return {"status": "success", "user": user}

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
async def read_index():
    with open("static/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.post("/api/upload")
async def upload_pdf(files: List[UploadFile] = File(...), user: str = Depends(verify_token)):
    processed_list = []
    for file in files:
        file_path = os.path.join("uploads", file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        extracted_data = parse_invoice(file_path)
        extracted_data["filename"] = file.filename
        processed_list.append(extracted_data)
        
    return {"status": "success", "data": processed_list}

@app.post("/api/save")
async def save_invoice(request: Request, db: Session = Depends(get_db), user: str = Depends(verify_token)):
    data = await request.json()
    
    db_invoice = models.Invoice(
        invoice_date=data.get("invoice_date"),
        invoice_number=data.get("invoice_number"),
        vkn=data.get("vkn"),
        company_name=data.get("company_name"),
        vat_rate=float(data.get("vat_rate", 0) or 0),
        base_amount=float(data.get("base_amount", 0)  or 0),
        vat_amount=float(data.get("vat_amount", 0)  or 0),
        total_amount=float(data.get("total_amount", 0)  or 0),
        expense_account=data.get("expense_account", "770"),
        vat_account=data.get("vat_account", "191"),
        vendor_account=data.get("vendor_account", "320")
    )
    db.add(db_invoice)
    db.commit()
    db.refresh(db_invoice)
    
    return {"status": "success", "message": "Muhasebeleştirildi", "invoice_id": db_invoice.id}

@app.post("/api/generate_batch")
async def generate_batch_report(request: BatchRequest, db: Session = Depends(get_db), user: str = Depends(verify_token)):
    invoices = db.query(models.Invoice).filter(models.Invoice.id.in_(request.invoice_ids)).all()
    if not invoices:
        return {"status": "error", "message": "Fatura bulunamadi"}
        
    date_str = str(invoices[0].id)
    pdf_filename = f"Toplu_Yevmiye_Fisi_Batch_{date_str}.pdf"
    pdf_path = os.path.join("outputs", pdf_filename)
    generate_batch_pdf(invoices, pdf_path)
    
    excel_filename = f"Toplu_Yevmiye_Fisi_Batch_{date_str}.xlsx"
    excel_path = os.path.join("outputs", excel_filename)
    generate_batch_excel(invoices, excel_path)
    
    return {
        "status": "success", 
        "pdf_url": f"/api/download/{pdf_filename}",
        "excel_url": f"/api/download/{excel_filename}"
    }

@app.get("/api/invoices")
async def get_all_invoices(db: Session = Depends(get_db), user: str = Depends(verify_token)):
    invoices = db.query(models.Invoice).order_by(models.Invoice.id.desc()).all()
    return {"status": "success", "data": invoices}

@app.delete("/api/invoices")
async def delete_invoices(request: BatchRequest, db: Session = Depends(get_db), user: str = Depends(verify_token)):
    db.query(models.Invoice).filter(models.Invoice.id.in_(request.invoice_ids)).delete(synchronize_session=False)
    db.commit()
    return {"status": "success", "message": f"{len(request.invoice_ids)} adet islem silindi."}

# Settings API
SETTINGS_FILE = "settings.json"

@app.get("/api/settings")
async def read_settings(user: str = Depends(verify_token)):
    if not os.path.exists(SETTINGS_FILE):
        return {"status": "success", "data": []}
    with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            data = []
    return {"status": "success", "data": data}

@app.post("/api/settings")
async def update_settings(request: Request, user: str = Depends(verify_token)):
    new_settings = await request.json()
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(new_settings, f, indent=4, ensure_ascii=False)
    return {"status": "success", "message": "Ayarlar kaydedildi."}

@app.get("/api/download/{filename}")
async def download_file(filename: str):
    file_path = os.path.join("outputs", filename)
    if filename.endswith(".xlsx"):
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    else:
        media_type = "application/pdf"
    return FileResponse(path=file_path, filename=filename, media_type=media_type)
