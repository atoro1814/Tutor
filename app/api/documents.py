import shutil
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.pdf_service import process_pdf_to_chunks
from app.services.rag_service import (
    index_pdf_chunks,
    list_indexed_documents,
    delete_document_chunks,
)

router = APIRouter(prefix="/documents", tags=["Documentos y PDFs"])

UPLOAD_DIR = Path("data/pdfs")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/upload")
def upload_pdf(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Solo se permiten archivos en formato PDF (.pdf).",
        )

    file_path = UPLOAD_DIR / file.filename

    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        chunks = process_pdf_to_chunks(str(file_path))
        total_indexed = index_pdf_chunks(chunks, source_name=file.filename)

        return {
            "status": "ok",
            "filename": file.filename,
            "chunks_indexed": total_indexed,
            "message": "PDF procesado e indexado correctamente en ChromaDB.",
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al procesar el PDF: {str(e)}",
        )
    finally:
        file.file.close()


@router.get("/")
def get_documents():
    documents = list_indexed_documents()
    return {
        "total": len(documents),
        "documents": documents,
    }


@router.delete("/{filename}")
def delete_document(filename: str):
    deleted_chunks = delete_document_chunks(filename)
    if deleted_chunks == 0:
        raise HTTPException(
            status_code=404,
            detail=f"No se encontró el documento '{filename}' en ChromaDB.",
        )

    # También elimina el archivo físico si existe en data/pdfs/
    file_path = UPLOAD_DIR / filename
    if file_path.exists():
        file_path.unlink()

    return {
        "status": "ok",
        "filename": filename,
        "chunks_deleted": deleted_chunks,
        "message": f"Documento '{filename}' eliminado de ChromaDB y del disco.",
    }