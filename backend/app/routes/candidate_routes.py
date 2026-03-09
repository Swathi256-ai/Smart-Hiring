from fastapi import APIRouter, UploadFile, File, HTTPException, Response
from typing import List
from app.controllers.candidate_controller import CandidateController

router = APIRouter()
controller = CandidateController()

@router.post("/extract-names")
async def extract_names(files: List[UploadFile] = File(...)):
    """Extract candidate names from uploaded resume files"""
    try:
        result = await controller.extract_names_from_files(files)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/process-files")
async def process_files(files: List[UploadFile] = File(...)):
    """
    Process uploaded files (supports zip, PDF, DOC, DOCX, JPG, etc.)
    Removes domain names from filenames and returns processed files in zip format
    """
    try:
        zip_bytes, zip_filename = await controller.process_files(files)
        
        return Response(
            content=zip_bytes,
            media_type="application/zip",
            headers={"Content-Disposition": f"attachment; filename={zip_filename}"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/extract-names/download-csv")
async def extract_names_download_csv(files: List[UploadFile] = File(...)):
    """Extract candidate names and download as CSV (legacy endpoint)"""
    try:
        result = await controller.extract_names_from_files(files)
        csv_content = controller.generate_csv(result["names"])
        
        return Response(
            content=csv_content,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=candidate_names.csv"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

