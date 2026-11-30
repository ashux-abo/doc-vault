from database import Base, engine, SessionLocal
import models

Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    file = models.File(
        owner_id=1,
        filename="demo.pdf",
        size=1234,
        content_type="application/json"
    )
    db.add(file)
    db.commit()
    db.refresh(file)

    print(
        f"id: {file.id}",
        f"owner id: {file.owner_id}",
        f"s3 key: {file.s3_key}", 
        f"s3 key type: {type(file.s3_key)}",
        f"filename: {file.filename}",
        f"size: {file.size}",
        f"content type: {file.content_type}",
        f"status: {file.status}",
        f"created at: {file.created_at}",
        sep="\n"
          )
finally:
    db.close()