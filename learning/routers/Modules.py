from fastapi import APIRouter, Depends, UploadFile, HTTPException, File
from sqlalchemy.orm import Session
from learning import schemas, database
from learning.repository import Modules as module_repo
from typing import List
import shutil
import os

from .. import models

router = APIRouter(prefix="/modules", tags=["modules"])
UPLOAD_DIR = "C:/Users/lenovo/Desktop/uploads"
@router.post("/module_create", response_model=schemas.ModulesRead)
def create_model(modules: schemas.ModulesCreate, db: Session = Depends(database.get_db)):
    return module_repo.Modules_create(modules, db)

@router.get("/{M_id}", response_model=schemas.ModulesQuizRead)
def get_model(M_id: int, db: Session = Depends(database.get_db)):
    return module_repo.Modules_read(M_id, db)

@router.post("/{module_id}/upload")
async def upload_content(
    module_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(database.get_db)
):
    module = db.query(models.Module).filter(models.Module.id == module_id).first()
    if not module:
        raise HTTPException(status_code=404, detail="Module not found")

    # Save the file locally
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Store the path in DB (comma-separated if multiple files)
    if module.content_files:
        module.content_files += f",{file_path}"
    else:
        module.content_files = file_path
    db.commit()
    db.refresh(module)

    return {"message": "File uploaded successfully", "path": file_path}