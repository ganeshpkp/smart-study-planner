
import pandas as pd
import joblib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

model = joblib.load(
    BASE_DIR / "study_risk_model.pkl"
)


def predict_risk(
    attendance,
    previous_marks,
    syllabus_completion,
    study_hours,
    days_to_exam,
    difficulty
):

    student_data = pd.DataFrame([{
        "attendance": attendance,
        "previous_marks": previous_marks,
        "syllabus_completion": syllabus_completion,
        "study_hours": study_hours,
        "days_to_exam": days_to_exam,
        "difficulty": difficulty
    }])

    prediction = model.predict(student_data)[0]

    return str(prediction)
