
# ==========================================
# IMPORTS
# ==========================================
from fastapi import Request
from core.rate_limiter import limiter
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
import os
from routers.notification_routes import (
    router as notification_router
)
from database.notification_repository import (
    create_notification_indexes
)
from routers.assessment_routes import router as assessment_router

from database.quiz_repository import create_quiz_indexes
from routers.rag_routes import router as rag_router

from database.document_repository import (
    create_document_indexes
)
from routers.preferences_routes import router as preferences_router
from routers.adaptive_routes import router as adaptive_router
from routers.progress_routes import router as progress_router

from database.progress_repository import create_progress_indexes
from routers.analytics_routes import router as analytics_router
from routers.study_session_routes import router as study_session_router

from database.study_session_repository import create_study_session_indexes
import logging

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Form
)

from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel, Field, ConfigDict

from pypdf.errors import PdfReadError


# ==========================================
# AUTHENTICATION AND SECURITY
# ==========================================

from core.dependencies import get_current_user


# ==========================================
# DATABASE
# ==========================================

from database.user_repository import create_user_indexes

from database.student_repository import create_student_indexes


# ==========================================
# API ROUTERS
# ==========================================

from routers.auth_routes import router as auth_router

from routers.student_routes import router as student_router

from routers.subject_routes import router as subject_router

from routers.timetable_routes import router as timetable_router


# ==========================================
# SCHEMAS
# ==========================================

from schemas.smart_timetable import SmartTimetableRequest

from schemas.syllabus import SyllabusRequest

from schemas.study_plan import DynamicStudyPlanRequest


# ==========================================
# SERVICES
# ==========================================

from services.smart_planner import generate_smart_timetable

from services.scheduler import allocate_study_hours

from services.syllabus_parser import parse_syllabus

from services.pdf_service import (
    extract_pdf_text,
    MAX_FILE_SIZE
)


# ==========================================
# MACHINE LEARNING MODEL
# ==========================================

from model.predict import predict_risk


# ==========================================
# LOGGING CONFIGURATION
# ==========================================

logging.basicConfig(
    level=logging.INFO
)

logger = logging.getLogger(__name__)


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(

    title="Smart Study Planner API",

    description=(
        "AI-powered personalized study planning system "
        "with machine learning, syllabus extraction, "
        "academic progress tracking and secure student profiles."
    ),

    version="1.0.0"

)
app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)

app.add_middleware(SlowAPIMiddleware)


# ==========================================
# INITIALIZE DATABASE INDEXES
# ==========================================
create_user_indexes()

create_student_indexes()

create_study_session_indexes()

create_progress_indexes()


create_document_indexes()

create_quiz_indexes()
create_notification_indexes()
# ==========================================
# CORS MIDDLEWARE
# ==========================================


allowed_origins = [
    origin.strip().rstrip("/")
    for origin in os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,"
        "http://127.0.0.1:5173,"
        "http://localhost:4173,"
        "http://127.0.0.1:4173"
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.middleware("http")
async def add_security_headers(request: Request, call_next):

    response = await call_next(request)

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

    response.headers["Permissions-Policy"] = (
        "camera=(), microphone=(), geolocation=()"
    )

    if request.url.scheme == "https":
        response.headers["Strict-Transport-Security"] = (
            "max-age=31536000"
        )

    return response


# ==========================================
# REGISTER API ROUTERS
# ==========================================

app.include_router(auth_router)
app.include_router(student_router)
app.include_router(subject_router)
app.include_router(timetable_router)
app.include_router(analytics_router)
app.include_router(study_session_router)
app.include_router(progress_router)
app.include_router(adaptive_router)
app.include_router(preferences_router)
app.include_router(rag_router)
app.include_router(assessment_router)
app.include_router(notification_router)
# ==========================================
# MACHINE LEARNING INPUT SCHEMA
# ==========================================

class StudentData(BaseModel):

    model_config = ConfigDict(
        allow_inf_nan=False
    )

    attendance: float = Field(
        ge=0, le=100
    )

    previous_marks: float = Field(
        ge=0, le=100
    )

    syllabus_completion: float = Field(
        ge=0, le=100
    )

    study_hours: float = Field(
        ge=0,
        le=24,
        description="Daily study hours"
    )

    days_to_exam: int = Field(
        ge=0
    )

    difficulty: int = Field(
        ge=1, le=5
    )


# ==========================================
# INDIVIDUAL SUBJECT SCHEMA
# ==========================================

class SubjectData(StudentData):

    subject: str = Field(
        min_length=1
    )


# ==========================================
# STUDY PLAN REQUEST SCHEMA
# ==========================================

class StudyPlanRequest(BaseModel):

    model_config = ConfigDict(
        allow_inf_nan=False
    )

    subjects: list[SubjectData] = Field(
        min_length=1
    )

    available_hours: float = Field(
        gt=0, le=168
    )


# ==========================================
# HOME / HEALTH CHECK
# PUBLIC ENDPOINT
# ==========================================

@app.get(
    "/",
    tags=["System"]
)
def home():

    return {

        "message": "Smart Study Planner API is running",

        "status": "success",

        "version": "1.0.0"

    }


# ==========================================
# ML ACADEMIC RISK PREDICTION
# PROTECTED ENDPOINT
# ==========================================

@app.post(

    "/predict",

    tags=["Machine Learning"],

    dependencies=[
        Depends(get_current_user)
    ]

)
def predict(student: StudentData):

    risk = predict_risk(

        attendance=student.attendance,

        previous_marks=student.previous_marks,

        syllabus_completion=student.syllabus_completion,

        study_hours=student.study_hours,

        days_to_exam=student.days_to_exam,

        difficulty=student.difficulty

    )

    return {

        "risk_level": str(risk),

        "status": "success",

        "experimental": True

    }


# ==========================================
# GENERATE PERSONALIZED STUDY PLAN
# PROTECTED ENDPOINT
# ==========================================

@app.post(

    "/study-plan",

    tags=["Study Planning"],

    dependencies=[
        Depends(get_current_user)
    ]

)
def generate_study_plan(
    request: StudyPlanRequest
):

    subjects = []

    for student in request.subjects:

        risk = predict_risk(

            attendance=student.attendance,

            previous_marks=student.previous_marks,

            syllabus_completion=student.syllabus_completion,

            study_hours=student.study_hours,

            days_to_exam=student.days_to_exam,

            difficulty=student.difficulty

        )

        subjects.append({

            "subject": student.subject,

            "risk_level": str(risk),

            "syllabus_completion":
                student.syllabus_completion,

            "days_to_exam":
                student.days_to_exam,

            "difficulty":
                student.difficulty

        })

    plan = allocate_study_hours(

        subjects,

        request.available_hours

    )

    return {

        "status": "success",

        "available_hours": request.available_hours,

        "study_plan": plan,

        "experimental": True

    }


# ==========================================
# PROCESS ACADEMIC PROFILE
# PROTECTED ENDPOINT
# ==========================================

@app.post(

    "/academic-profile",

    tags=["Academic Profile"],

    dependencies=[
        Depends(get_current_user)
    ]

)
def create_academic_profile(
    request: DynamicStudyPlanRequest
):

    subjects = []

    for subject in request.subjects:

        total_topics = 0

        total_completion = 0

        for module in subject.modules:

            for topic in module.topics:

                total_topics += 1

                total_completion += topic.completion

        syllabus_completion = (

            round(
                total_completion / total_topics,
                2
            )

            if total_topics > 0

            else None

        )

        subjects.append({

            "subject_id": subject.subject_id,

            "subject_name": subject.subject_name,

            "total_modules": len(subject.modules),

            "total_topics": total_topics,

            "syllabus_completion":
                syllabus_completion,

            "exam_date": subject.exam_date

        })

    availability = (

        request.preferences.daily_availability.model_dump()

    )

    total_available_hours = sum(
        availability.values()
    )

    return {

        "status": "success",

        "student": request.student,

        "total_subjects": len(request.subjects),

        "subjects_summary": subjects,

        "weekly_available_hours":
            total_available_hours,

        "academic_profile":
            request.model_dump(mode="json")

    }


# ==========================================
# GEMINI SYLLABUS EXTRACTION
# PROTECTED ENDPOINT
# ==========================================

@app.post(

    "/parse-syllabus",

    tags=["AI Syllabus Extraction"],

    dependencies=[
        Depends(get_current_user)
    ]

)
def extract_syllabus(
    request: SyllabusRequest
):

    try:

        result = parse_syllabus(

            subject_name=request.subject_name,

            syllabus_text=request.syllabus_text

        )

        return {

            "status": "success",

            "message":
                "Syllabus extracted successfully",

            "requires_review": True,

            "subject": result

        }

    except Exception as e:

        logger.error(

            "Syllabus extraction failed: %s",

            type(e).__name__

        )

        raise HTTPException(

            status_code=502,

            detail=(
                "Syllabus extraction failed. "
                "Please try again."
            )

        ) from e


# ==========================================
# PDF SYLLABUS UPLOAD AND EXTRACTION
# PROTECTED ENDPOINT
# ==========================================

@app.post(

    "/upload-syllabus",

    tags=["AI Syllabus Extraction"],

    dependencies=[
        Depends(get_current_user)
    ]

)
def upload_syllabus(

    subject_name: str = Form(...),

    file: UploadFile = File(...)

):

    try:

        # Validate subject name

        subject_name = subject_name.strip()

        if not subject_name or len(subject_name) > 200:

            raise HTTPException(

                status_code=400,

                detail="Enter a valid subject name"

            )

        # Validate file extension

        if (
            not file.filename
            or not file.filename.lower().endswith(".pdf")
        ):

            raise HTTPException(

                status_code=400,

                detail="Only PDF files are supported"

            )

        # Read uploaded PDF

        file_bytes = file.file.read(
            MAX_FILE_SIZE + 1
        )

        # Validate file size

        if len(file_bytes) > MAX_FILE_SIZE:

            raise HTTPException(

                status_code=413,

                detail="PDF exceeds the 10 MB limit"

            )

        # Extract text from PDF

        try:

            syllabus_text = extract_pdf_text(
                file_bytes
            )

        except (ValueError, PdfReadError) as e:

            raise HTTPException(

                status_code=400,

                detail=str(e)

            ) from e

        # Send extracted text to Gemini

        try:

            result = parse_syllabus(

                subject_name=subject_name,

                syllabus_text=syllabus_text

            )

        except Exception as e:

            logger.error(

                "Syllabus parsing failed: %s",

                type(e).__name__

            )

            raise HTTPException(

                status_code=502,

                detail=(
                    "AI syllabus extraction failed. "
                    "Please try again."
                )

            ) from e

        return {

            "status": "success",

            "message":
                "PDF syllabus extracted successfully",

            "filename": file.filename,

            "extracted_characters":
                len(syllabus_text),

            "requires_review": True,

            "subject": result

        }

    finally:

        file.file.close()


# ==========================================
# GENERATE SMART TIMETABLE
# PROTECTED ENDPOINT
# ==========================================

@app.post(

    "/smart-timetable",

    tags=["Study Planning"],

    dependencies=[
        Depends(get_current_user)
    ]

)
def create_smart_timetable(
    request: SmartTimetableRequest
):

    try:

        result = generate_smart_timetable(
            request
        )

        return result

    except ValueError as e:

        raise HTTPException(

            status_code=400,

            detail=str(e)

        ) from e

    except Exception as e:

        logger.error(

            "Smart timetable generation failed: %s",

            type(e).__name__

        )

        raise HTTPException(

            status_code=500,

            detail="Unable to generate smart timetable"

        ) from e

@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "healthy",
        "service": "StudyFlow AI Backend",
        "version": "1.0.0"
    }
