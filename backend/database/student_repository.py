
from datetime import datetime, timezone

from bson import ObjectId

from database.connection import get_database


db = get_database()

students = db["students"]


# Convert MongoDB document into JSON-compatible data

def serialize_student(student):

    if student is None:
        return None

    student["_id"] = str(student["_id"])

    return student


# CREATE STUDENT

def create_student(student_data):

    document = {
        **student_data
    }

    document.pop("_id", None)

    document["created_at"] = datetime.now(
        timezone.utc
    )

    document["updated_at"] = datetime.now(
        timezone.utc
    )

    result = students.insert_one(document)

    return get_student(str(result.inserted_id))


# READ SINGLE STUDENT

def get_student(student_id):

    if not ObjectId.is_valid(student_id):

        raise ValueError("Invalid student ID")

    student = students.find_one({

        "_id": ObjectId(student_id)

    })

    return serialize_student(student)


# READ ALL STUDENTS

def get_all_students(limit=100):

    if not 1 <= limit <= 100:

        raise ValueError("Invalid limit")

    records = students.find().limit(limit)

    return [
        serialize_student(student)
        for student in records
    ]


# UPDATE STUDENT

def update_student(student_id, updated_data):

    if not ObjectId.is_valid(student_id):

        raise ValueError("Invalid student ID")

    updated_data = dict(updated_data)

    updated_data.pop("_id", None)

    updated_data.pop("created_at", None)

    updated_data["updated_at"] = datetime.now(
        timezone.utc
    )

    result = students.update_one(

        {"_id": ObjectId(student_id)},

        {"$set": updated_data}

    )

    if result.matched_count == 0:

        return None

    return get_student(student_id)


# DELETE STUDENT

def delete_student(student_id):

    if not ObjectId.is_valid(student_id):

        raise ValueError("Invalid student ID")

    result = students.delete_one({

        "_id": ObjectId(student_id)

    })

    return result.deleted_count > 0


# ==========================================
# CREATE STUDENT OWNERSHIP INDEX
# ==========================================

def create_student_indexes():

    students.create_index(
        "user_id",
        unique=True,
        partialFilterExpression={
            "user_id": {"$type": "string"}
        }
    )


# ==========================================
# GET STUDENT BY AUTHENTICATED USER ID
# ==========================================

def get_student_by_user_id(user_id):

    student = students.find_one({

        "user_id": user_id

    })

    return serialize_student(student)


# ==========================================
# CHECK STUDENT OWNERSHIP
# ==========================================

def get_owned_student(student_id, user_id):

    if not ObjectId.is_valid(student_id):

        raise ValueError("Invalid student ID")

    student = students.find_one({

        "_id": ObjectId(student_id),

        "user_id": user_id

    })

    return serialize_student(student)


if __name__ == "__main__":

    from pprint import pprint

    while True:

        print("\n===== STUDENT DATABASE =====")

        print("1. Create student")
        print("2. Get student")
        print("3. Get all students")
        print("4. Update student")
        print("5. Delete student")
        print("6. Exit")

        choice = input("\nEnter your choice: ")

        try:

            if choice == "1":

                student_data = {

                    "full_name": input("Full name: "),

                    "college": input("College name: "),

                    "course": input("Course: "),

                    "branch": input("Branch: "),

                    "semester": int(input("Semester: ")),

                    "subjects": []

                }

                result = create_student(student_data)

                print("\nStudent created successfully!")

                pprint(result)

            elif choice == "2":

                student_id = input("Enter student ID: ")

                result = get_student(student_id)

                if result:

                    pprint(result)

                else:

                    print("Student not found")

            elif choice == "3":

                result = get_all_students()

                pprint(result)

            elif choice == "4":

                student_id = input("Enter student ID: ")

                updated_data = {

                    "full_name": input("Updated full name: "),

                    "college": input("Updated college: "),

                    "course": input("Updated course: "),

                    "branch": input("Updated branch: "),

                    "semester": int(input("Updated semester: "))

                }

                result = update_student(
                    student_id,
                    updated_data
                )

                if result:

                    print("Student updated successfully!")

                    pprint(result)

                else:

                    print("Student not found")

            elif choice == "5":

                student_id = input("Enter student ID: ")

                confirmation = input(
                    "Confirm deletion (yes/no): "
                )

                if confirmation.lower() == "yes":

                    result = delete_student(student_id)

                    if result:

                        print("Student deleted successfully!")

                    else:

                        print("Student not found")

                else:

                    print("Deletion cancelled")

            elif choice == "6":

                print("Exiting program...")

                break

            else:

                print("Invalid choice")

        except Exception as e:

            print("Error:", type(e).__name__)
