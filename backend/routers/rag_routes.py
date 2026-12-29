
import logging

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Form
)

from pypdf.errors import PdfReadError

from core.dependencies import (
    require_student_owner
)

from schemas.rag import (
    DocumentCreate,
    ChatRequest
)

from services.pdf_service import (
    extract_pdf_text,
    MAX_FILE_SIZE
)

from services.rag_service import (
    process_document,
    answer_question
)

from database.document_repository import (
    get_documents,
    get_document,
    delete_document
)


logger = logging.getLogger(__name__)


router = APIRouter(

    prefix="/students/{student_id}/ai",

    tags=["AI Study Assistant"]

)


def validate_subject(student, subject_id):

    if subject_id is None:
        return

    if not any(

        subject["subject_id"] == subject_id

        for subject in student.get("subjects", [])

    ):

        raise HTTPException(

            status_code=404,

            detail="Subject not found"

        )


# ==========================================
# ADD TEXT DOCUMENT
# ==========================================

@router.post("/documents", status_code=201)
def add_document(

    student_id: str,

    request: DocumentCreate,

    student: dict = Depends(require_student_owner)

):

    validate_subject(
        student,
        request.subject_id
    )

    try:

        document = process_document(

            str(student["_id"]),

            student["user_id"],

            request.title,

            request.text,

            request.subject_id

        )

        return {

            "status": "success",

            "document": document

        }

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        ) from e

    except Exception as e:

        logger.error(
            "Document processing failed: %s",
            type(e).__name__
        )

        raise HTTPException(

            status_code=502,

            detail="Unable to process document"

        ) from e


# ==========================================
# UPLOAD PDF
# ==========================================

@router.post("/documents/upload", status_code=201)
def upload_document(

    student_id: str,

    title: str = Form(...),

    file: UploadFile = File(...),

    subject_id: str = Form(None),

    student: dict = Depends(require_student_owner)

):

    try:

        title = title.strip()

        subject_id = subject_id or None

        validate_subject(student, subject_id)

        if not 1 <= len(title) <= 200:

            raise HTTPException(
                status_code=400,
                detail="Invalid document title"
            )

        if not (file.filename or "").lower().endswith(
            ".pdf"
        ):

            raise HTTPException(
                status_code=400,
                detail="Only PDF files are supported"
            )

        content = file.file.read(
            MAX_FILE_SIZE + 1
        )

        if len(content) > MAX_FILE_SIZE:

            raise HTTPException(
                status_code=413,
                detail="File exceeds maximum size"
            )

        try:

            text = extract_pdf_text(content)

        except (ValueError, PdfReadError) as e:

            raise HTTPException(
                status_code=400,
                detail=str(e)
            ) from e

        document = process_document(

            str(student["_id"]),

            student["user_id"],

            title,

            text,

            subject_id,

            file.filename

        )

        return {

            "status": "success",

            "document": document

        }

    except HTTPException:

        raise

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        ) from e

    except Exception as e:

        logger.error(
            "PDF processing failed: %s",
            type(e).__name__
        )

        raise HTTPException(
            status_code=502,
            detail="Unable to process PDF"
        ) from e

    finally:

        file.file.close()


# ==========================================
# GET DOCUMENTS
# ==========================================

@router.get("/documents")
def list_documents(

    student_id: str,

    student: dict = Depends(require_student_owner)

):

    documents = get_documents(

        str(student["_id"]),

        student["user_id"]

    )

    return {

        "status": "success",

        "total_documents": len(documents),

        "documents": documents

    }


# ==========================================
# DELETE DOCUMENT
# ==========================================

@router.delete("/documents/{document_id}")
def remove_document(

    student_id: str,

    document_id: str,

    student: dict = Depends(require_student_owner)

):

    try:

        deleted = delete_document(

            str(student["_id"]),

            student["user_id"],

            document_id

        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        ) from e

    if not deleted:

        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return {

        "status": "success",

        "message": "Document deleted successfully"

    }


# ==========================================
# AI CHATBOT
# ==========================================

@router.post("/chat")
def chat_with_documents(

    student_id: str,

    request: ChatRequest,

    student: dict = Depends(require_student_owner)

):

    validate_subject(
        student,
        request.subject_id
    )

    try:

        if request.document_id:

            document = get_document(

                str(student["_id"]),

                student["user_id"],

                request.document_id

            )

            if document is None:

                raise HTTPException(
                    status_code=404,
                    detail="Document not found"
                )

        return answer_question(

            str(student["_id"]),

            student["user_id"],

            request.question,

            request.subject_id,

            request.document_id,

            request.top_k

        )

    except HTTPException:

        raise

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        ) from e

    except Exception as e:

        logger.error(
            "AI assistant failed: %s",
            type(e).__name__
        )

        raise HTTPException(

            status_code=502,

            detail="AI assistant temporarily unavailable"

        ) from e
