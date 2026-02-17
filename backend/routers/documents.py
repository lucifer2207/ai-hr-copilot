from fastapi import APIRouter, UploadFile, File, Depends
from backend.services.document_service import process_document_for_company
from backend.dependencies.auth import get_current_user

router = APIRouter()

@router.post("/upload_document")
def upload_document(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    company_id = current_user["company_id"]

    result = process_document_for_company(company_id, file)
    return result
