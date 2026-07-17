from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Doctor, Specialty
from app.schemas import DoctorOut, DoctorProfileUpdate, SpecialtyOut

router = APIRouter(prefix="/doctors", tags=["Doctors"])


@router.get("", response_model=List[DoctorOut])
def list_doctors(db: Session = Depends(get_db)):
    return db.query(Doctor).order_by(Doctor.name.asc()).all()


@router.get("/specialties", response_model=List[SpecialtyOut])
def list_specialties(db: Session = Depends(get_db)):
    return db.query(Specialty).order_by(Specialty.name.asc()).all()


@router.get("/{doctor_id}", response_model=DoctorOut)
def get_doctor(doctor_id: str, db: Session = Depends(get_db)):
    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return doctor


@router.put("/{doctor_id}/profile", response_model=DoctorOut)
def update_profile(doctor_id: str, update: DoctorProfileUpdate, db: Session = Depends(get_db)):
    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")

    if update.interests is not None:
        doctor.interests = update.interests
    if update.content_preferences is not None:
        doctor.content_preferences = update.content_preferences
    if update.practice_type is not None:
        doctor.practice_type = update.practice_type
    if update.specialty_id is not None:
        doctor.specialty_id = update.specialty_id

    db.commit()
    db.refresh(doctor)

    # Preferences drive the ranking - emit an event so the background worker
    # rebuilds this doctor's feed offline (real recsys pattern), rather than
    # rescoring on the next request.
    from app.tasks import enqueue_feed_recompute
    enqueue_feed_recompute(doctor_id, reason="profile_updated")

    return doctor
