from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List
import io
from openpyxl import Workbook
from dotenv import load_dotenv

load_dotenv()

from database import engine, get_db, Base
from models import Transaction
from schemas import TopupRequest, TopupResponse, TransactionOut, CarrierInfo
from reloadly_service import reloadly_service
from payment_links import get_payment_link, PAYMENT_LINKS

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Mexico Phone Topups API",
    description="API for phone top-ups in Mexico via Reloadly",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Carrier configurations
# display_amount = what user sees (actual topup value)
# api_amount = what we send to Reloadly API
CARRIERS = {
    "telcel": {
        "id": "telcel",
        "name": "Telcel",
        "logo": "📱",
        "color": "#0033A0",
        "has_packages": True,
        "amounts": [
            {"display": 20, "api": 36.41},
            {"display": 30, "api": 54.61},
            {"display": 50, "api": 91.02},
            {"display": 80, "api": 145.63},
            {"display": 100, "api": 182.04},
            {"display": 150, "api": 273.06},
            {"display": 200, "api": 364.08},
            {"display": 300, "api": 546.12},
            {"display": 400, "api": 728.16},
            {"display": 500, "api": 910.2},
        ],
        "packages": [
            {"name": "Amigo Sin Límite $20", "display_amount": 20, "api_amount": 36.41, "days": 1, "data": "100 MB", "description": "100 MB + WhatsApp ilimitado + 200 MB Redes Sociales"},
            {"name": "Amigo Sin Límite $30", "display_amount": 30, "api_amount": 54.61, "days": 3, "data": "120 MB", "description": "120 MB + WhatsApp ilimitado + 300 MB Redes Sociales"},
            {"name": "Amigo Sin Límite $50", "display_amount": 50, "api_amount": 91.02, "days": 7, "data": "400 MB", "description": "400 MB + WhatsApp ilimitado + 500 MB Redes Sociales"},
            {"name": "Amigo Sin Límite $80", "display_amount": 80, "api_amount": 145.63, "days": 13, "data": "500 MB", "description": "500 MB + WhatsApp ilimitado + 1 GB Redes Sociales"},
            {"name": "Amigo Sin Límite $100", "display_amount": 100, "api_amount": 182.04, "days": 15, "data": "1.3 GB", "description": "1.3 GB + WhatsApp ilimitado + Redes Sociales ilimitadas"},
            {"name": "Amigo Sin Límite $150", "display_amount": 150, "api_amount": 273.06, "days": 26, "data": "2 GB", "description": "2 GB + WhatsApp ilimitado + Redes Sociales ilimitadas"},
            {"name": "Amigo Sin Límite $200", "display_amount": 200, "api_amount": 364.08, "days": 30, "data": "3 GB", "description": "3 GB + WhatsApp ilimitado + Redes Sociales ilimitadas"},
            {"name": "Amigo Sin Límite $300", "display_amount": 300, "api_amount": 546.12, "days": 30, "data": "4 GB", "description": "4 GB + WhatsApp ilimitado + Redes Sociales ilimitadas"},
        ]
    },
    "att": {
        "id": "att",
        "name": "AT&T México",
        "logo": "📶",
        "color": "#00A8E0",
        "has_packages": False,
        "amounts": [
            {"display": 30, "api": 54.61},
            {"display": 50, "api": 91.02},
            {"display": 100, "api": 182.04},
            {"display": 150, "api": 273.06},
            {"display": 200, "api": 364.08},
            {"display": 300, "api": 546.12},
            {"display": 500, "api": 910.2},
        ],
        "packages": None
    },
    "movistar": {
        "id": "movistar",
        "name": "Movistar",
        "logo": "📞",
        "color": "#019DF4",
        "has_packages": False,
        "amounts": [
            {"display": 20, "api": 36.41},
            {"display": 30, "api": 54.61},
            {"display": 50, "api": 91.02},
            {"display": 60, "api": 109.22},
            {"display": 100, "api": 182.04},
            {"display": 120, "api": 218.45},
            {"display": 150, "api": 273.06},
            {"display": 200, "api": 364.08},
            {"display": 300, "api": 546.12},
            {"display": 500, "api": 910.2},
        ],
        "packages": None
    },
    "unefon": {
        "id": "unefon",
        "name": "Unefon",
        "logo": "🎯",
        "color": "#FF6B00",
        "has_packages": False,
        "amounts": [
            {"display": 30, "api": 54.61},
            {"display": 50, "api": 91.02},
            {"display": 100, "api": 182.04},
            {"display": 150, "api": 273.06},
            {"display": 200, "api": 364.08},
            {"display": 300, "api": 546.12},
            {"display": 500, "api": 910.2},
        ],
        "packages": None
    }
}


@app.get("/")
async def root():
    return {"message": "Mexico Phone Topups API", "status": "running"}


@app.get("/api/carriers", response_model=List[CarrierInfo])
async def get_carriers():
    """Get list of available carriers with their configurations."""
    return list(CARRIERS.values())


@app.get("/api/carriers/{carrier_id}", response_model=CarrierInfo)
async def get_carrier(carrier_id: str):
    """Get a specific carrier's information."""
    if carrier_id not in CARRIERS:
        raise HTTPException(status_code=404, detail="Carrier not found")
    return CARRIERS[carrier_id]


@app.get("/api/payment-link/{amount}")
async def get_payment_link_endpoint(amount: float):
    """Get payment link for a given amount."""
    link = get_payment_link(amount)
    if link:
        return {"amount": amount, "link": link}
    raise HTTPException(status_code=404, detail="No payment link for this amount")


@app.get("/api/payment-links")
async def get_all_payment_links():
    """Get all payment links."""
    return PAYMENT_LINKS


def get_api_amount(carrier_id: str, display_amount: float, is_package: bool = False, package_name: str = None) -> float:
    """Convert display amount to API amount for Reloadly."""
    carrier = CARRIERS.get(carrier_id.lower())
    if not carrier:
        return display_amount
    
    # Check packages first if it's a package
    if is_package and carrier.get("packages"):
        for pkg in carrier["packages"]:
            if pkg.get("display_amount") == display_amount or pkg.get("name") == package_name:
                return pkg.get("api_amount", display_amount)
    
    # Check regular amounts
    for amt in carrier.get("amounts", []):
        if amt.get("display") == display_amount:
            return amt.get("api", display_amount)
    
    return display_amount


@app.post("/api/topup", response_model=TopupResponse)
async def execute_topup(request: TopupRequest, db: Session = Depends(get_db)):
    """Execute a phone top-up."""
    
    # Validate carrier
    if request.carrier.lower() not in CARRIERS:
        raise HTTPException(status_code=400, detail="Invalid carrier")
    
    # Get the API amount from display amount
    api_amount = get_api_amount(
        request.carrier, 
        request.amount, 
        request.is_package, 
        request.package_name
    )
    
    # Create transaction record (store display amount for user)
    transaction = Transaction(
        phone_number=request.phone_number,
        carrier=request.carrier,
        amount=request.amount,  # Store display amount
        package_name=request.package_name,
        is_package=request.is_package,
        status="pending"
    )
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    
    try:
        # Execute top-up via Reloadly with API amount
        result = await reloadly_service.execute_topup(
            phone_number=request.phone_number,
            carrier=request.carrier,
            amount=api_amount,  # Send API amount to Reloadly
            is_package=request.is_package
        )
        
        if result["success"]:
            transaction.status = "success"
            transaction.reloadly_transaction_id = result.get("transaction_id")
            db.commit()
            
            return TopupResponse(
                success=True,
                message=f"¡Recarga exitosa! Se han enviado ${request.amount:.0f} MXN a {request.phone_number}",
                transaction_id=transaction.id,
                reloadly_transaction_id=result.get("transaction_id")
            )
        else:
            transaction.status = "failed"
            transaction.error_message = result.get("error", "Unknown error")
            db.commit()
            
            return TopupResponse(
                success=False,
                message=f"Error en la recarga: {result.get('error', 'Unknown error')}",
                transaction_id=transaction.id
            )
            
    except Exception as e:
        transaction.status = "failed"
        transaction.error_message = str(e)
        db.commit()
        
        return TopupResponse(
            success=False,
            message=f"Error en la recarga: {str(e)}",
            transaction_id=transaction.id
        )


@app.get("/api/transactions", response_model=List[TransactionOut])
async def get_transactions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get list of all transactions."""
    transactions = db.query(Transaction).order_by(
        Transaction.created_at.desc()
    ).offset(skip).limit(limit).all()
    return transactions


@app.get("/api/transactions/export")
async def export_transactions(db: Session = Depends(get_db)):
    """Export all transactions to Excel."""
    transactions = db.query(Transaction).order_by(
        Transaction.created_at.desc()
    ).all()
    
    # Create workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Recargas"
    
    # Headers
    headers = [
        "ID", "Teléfono", "Compañía", "Monto (MXN)", "Paquete",
        "Es Paquete", "Estado", "ID Reloadly", "Error", "Fecha"
    ]
    ws.append(headers)
    
    # Style headers
    for cell in ws[1]:
        cell.font = cell.font.copy(bold=True)
    
    # Data rows
    for t in transactions:
        ws.append([
            t.id,
            t.phone_number,
            t.carrier,
            t.amount,
            t.package_name or "-",
            "Sí" if t.is_package else "No",
            t.status,
            t.reloadly_transaction_id or "-",
            t.error_message or "-",
            t.created_at.strftime("%Y-%m-%d %H:%M:%S") if t.created_at else "-"
        ])
    
    # Adjust column widths
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # Save to bytes
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=recargas.xlsx"}
    )


@app.get("/api/operators")
async def get_operators():
    """Get operators from Reloadly API (for debugging/setup)."""
    try:
        operators = await reloadly_service.get_operators("MX")
        return operators
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
