import uuid
import s3
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from botocore.exceptions import BotoCoreError, ClientError

from config import settings
from database import get_db
from deps import get_current_user
from models import File, User
from schemas import FileOut, UploadUrlRequest, UploadUrlResponse

router = APIRouter(prefix="/files", tags=["files"])

@router.get("", response_model=list[FileOut])
def list_files(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    files = db.scalars(
        select(File).where(File.owner_id == user.id).order_by(File.created_at.desc())
    ).all()
    return files


@router.post("/upload-url", response_model=UploadUrlResponse)
def create_upload_url(
    body: UploadUrlRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    s3_key = f"{current_user.id}/{uuid.uuid4()}"
    try:
        upload_url = s3.create_presigned_upload_url(s3_key, body.content_type)
    except (BotoCoreError, ClientError):
        raise HTTPException(status_code=500, detail="Could not create upload URL")

    file = File(
        owner_id=current_user.id,
        s3_key=s3_key,
        filename=body.filename,
        size=body.size,
        content_type=body.content_type,
    )
    db.add(file)
    db.commit()
    db.refresh(file)

    return UploadUrlResponse(
        file_id=file.id,
        upload_url=upload_url,
        expires_in=settings.presigned_url_expiry_seconds,
    )