
import os

from pathlib import Path

from dotenv import load_dotenv

from pymongo import MongoClient


# Locate the backend directory

BASE_DIR = Path(__file__).resolve().parent.parent


# Load environment variables

load_dotenv(BASE_DIR / ".env")


MONGODB_URI = os.getenv("MONGODB_URI")

DATABASE_NAME = os.getenv(
    "MONGODB_DATABASE",
    "smart_study_planner"
)


# Validate configuration

if not MONGODB_URI:

    raise ValueError(
        "MONGODB_URI is missing from .env"
    )


# Create MongoDB client

client = MongoClient(

    MONGODB_URI,

    serverSelectionTimeoutMS=10000,

    connectTimeoutMS=10000

)


# Select database

db = client[DATABASE_NAME]


# Database access function

def get_database():

    return db


# Test database connection

def test_connection():

    client.admin.command("ping")

    return True


# Run connection test

if __name__ == "__main__":

    try:

        print("Connecting to MongoDB Atlas...")

        test_connection()

        print("\nMongoDB connected successfully!")

        print("Database name:", DATABASE_NAME)

        print("\nDatabase connection is working.")

    except Exception as e:

        print("\nMongoDB connection failed")

        print("Error type:", type(e).__name__)
        print("Error code:", getattr(e, "code", None))

    finally:

        client.close()
