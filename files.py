from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from deps import get_current_user
from models import File, User
from schemas import FileOut

router = APIRouter(prefix="/files", tags=["files"])

@router.get("", response_model=list[FileOut])
def list_files(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    files = db.scalars(
        select(File).where(File.owner_id == user.id).order_by(File.created_at.desc())
    ).all()
    return files
