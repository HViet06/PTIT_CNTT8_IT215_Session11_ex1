from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

engine = create_engine("mysql+pymysql://root:12345678@localhost:3306/parking_db")
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class ParkingSlotModel(Base):
    __tablename__ = "parking_slots"
    id = Column(Integer, primary_key=True, autoincrement=True)
    slot_code = Column(String(50), unique=True, nullable=False)
    zone_name = Column(String(255), nullable=False)
    max_weight = Column(Integer, nullable=False)
    is_available = Column(Boolean, default=True)

class ParkingSlotCreate(BaseModel):
    slot_code: str
    zone_name: str
    max_weight: int

app = FastAPI()

@app.post("/parking-slots")
def create_parking_slot(slot: ParkingSlotCreate, request: Request):
    db = SessionLocal()
    try:
        exist = db.query(ParkingSlotModel).filter(ParkingSlotModel.slot_code == slot.slot_code).first()
        if exist:
            raise HTTPException(status_code=400, detail="Mã vị trí đỗ đã tồn tại")

        obj = ParkingSlotModel(
            slot_code=slot.slot_code,
            zone_name=slot.zone_name,
            max_weight=slot.max_weight
        )
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return {
            "statusCode": 201,
            "message": "Thêm vị trí đỗ xe thành công",
            "error": None,
            "data": {
                "id": obj.id,
                "slot_code": obj.slot_code,
                "zone_name": obj.zone_name,
                "max_weight": obj.max_weight,
                "is_available": obj.is_available
            },
            "path": str(request.url.path),
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@app.get("/parking-slots")
def get_parking_slots(request: Request):
    db = SessionLocal()
    slots = db.query(ParkingSlotModel).all()
    data = []
    for s in slots:
        data.append({
            "id": s.id,
            "slot_code": s.slot_code,
            "zone_name": s.zone_name,
            "max_weight": s.max_weight,
            "is_available": s.is_available
        })
    db.close()
    return {
        "statusCode": 200,
        "message": "Danh sách vị trí đỗ xe",
        "error": None,
        "data": data,
        "path": str(request.url.path),
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }
