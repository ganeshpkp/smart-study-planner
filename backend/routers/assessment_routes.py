
import logging

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from core.dependencies import require_student_owner

from schemas.assessment import (
    NotesRequest,
    QuizRequest,
    QuizSubmission
)

from services.assessment_service import (
    generate_notes,
    generate_quiz,
    evaluate_quiz,
    public_quiz,
    analyze_weak_topics
)

from database.quiz_repository import (
    get_quiz,
    get_quizzes,
    get_attempts
)

from database.document_repository import (
    get_document
)


logger = logging.getLogger(__name__)


router = APIRouter(

    prefix="/students/{student_id}/ai",

    tags=["AI Notes and Assessments"]

)


def validate_references(student, request):

    if request.subject_id:

        if not any(

            subject["subject_id"] == request.subject_id

            for subject in student.get("subjects", [])

        ):

            raise HTTPException(
                status_code=404,
                detail="Subject not found"
            )

    if request.document_id:

        try:

            document = get_document(

                str(student["_id"]),

                student["user_id"],

                request.document_id

            )

        except ValueError as e:

            raise HTTPException(
                status_code=400,
                detail=str(e)
            ) from e

        if document is None:

            raise HTTPException(
                status_code=404,
                detail="Document not found"
            )

        if (
            request.subject_id
            and document.get("subject_id")
            != request.subject_id
        ):

            raise HTTPException(
                status_code=400,
                detail="Document does not match subject"
            )


# AI NOTES

@router.post("/notes")
def create_notes(

    student_id: str,

    request: NotesRequest,

    student: dict = Depends(require_student_owner)

):

    validate_references(student, request)

    try:

        return generate_notes(

            str(student["_id"]),

            student["user_id"],

            request

        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        ) from e

    except Exception as e:

        logger.error(
            "Notes generation failed: %s",
            type(e).__name__
        )

        raise HTTPException(
            status_code=502,
            detail="Unable to generate notes"
        ) from e


# GENERATE QUIZ

@router.post("/quizzes/generate", status_code=201)
def create_quiz(

    student_id: str,

    request: QuizRequest,

    student: dict = Depends(require_student_owner)

):

    validate_references(student, request)

    try:

        return generate_quiz(

            str(student["_id"]),

            student["user_id"],

            request

        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        ) from e

    except Exception as e:

        logger.error(
            "Quiz generation failed: %s",
            type(e).__name__
        )

        raise HTTPException(
            status_code=502,
            detail="Unable to generate quiz"
        ) from e


# LIST QUIZZES

@router.get("/quizzes")
def list_quizzes(

    student_id: str,

    student: dict = Depends(require_student_owner)

):

    return {

        "status": "success",

        "quizzes": get_quizzes(

            str(student["_id"]),

            student["user_id"]

        )

    }


# QUIZ HISTORY

@router.get("/quizzes/history")
def quiz_history(

    student_id: str,

    student: dict = Depends(require_student_owner)

):

    return {

        "status": "success",

        "attempts": get_attempts(

            str(student["_id"]),

            student["user_id"]

        )

    }


# WEAK TOPICS

@router.get("/quizzes/weak-topics")
def weak_topics(

    student_id: str,

    student: dict = Depends(require_student_owner)

):

    attempts = get_attempts(

        str(student["_id"]),

        student["user_id"]

    )

    return analyze_weak_topics(attempts)


# RETRIEVE QUIZ

@router.get("/quizzes/{quiz_id}")
def retrieve_quiz(

    student_id: str,

    quiz_id: str,

    student: dict = Depends(require_student_owner)

):

    try:

        quiz = get_quiz(

            str(student["_id"]),

            student["user_id"],

            quiz_id

        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        ) from e

    if quiz is None:

        raise HTTPException(
            status_code=404,
            detail="Quiz not found"
        )

    return {

        "status": "success",

        "quiz": public_quiz(quiz)

    }


# SUBMIT QUIZ

@router.post("/quizzes/{quiz_id}/submit")
def submit_quiz(

    student_id: str,

    quiz_id: str,

    request: QuizSubmission,

    student: dict = Depends(require_student_owner)

):

    try:

        quiz = get_quiz(

            str(student["_id"]),

            student["user_id"],

            quiz_id

        )

        if quiz is None:

            raise HTTPException(
                status_code=404,
                detail="Quiz not found"
            )

        return evaluate_quiz(

            str(student["_id"]),

            student["user_id"],

            quiz,

            request.answers

        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        ) from e
