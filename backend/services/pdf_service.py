
from pypdf import PdfReader
from io import BytesIO


MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_PAGES = 50
MAX_TEXT_LENGTH = 50000


def extract_pdf_text(file_bytes: bytes) -> str:

    if not file_bytes:
        raise ValueError("PDF file is empty")

    if len(file_bytes) > MAX_FILE_SIZE:
        raise ValueError("PDF must be smaller than 10 MB")

    if not file_bytes.startswith(b"%PDF-"):
        raise ValueError("Invalid PDF file")

    reader = PdfReader(BytesIO(file_bytes))

    if reader.is_encrypted:
        raise ValueError("Password-protected PDFs are not supported")

    if len(reader.pages) > MAX_PAGES:
        raise ValueError("PDF cannot exceed 50 pages")

    pages = []

    for page in reader.pages:

        text = page.extract_text()

        if text:
            pages.append(text)

    extracted_text = "\n\n".join(pages).strip()

    if len(extracted_text) < 10:
        raise ValueError(
            "No readable text found in the PDF"
        )

    if len(extracted_text) > MAX_TEXT_LENGTH:
        raise ValueError("Extracted text exceeds 50000 characters")

    return extracted_text


# Test PDF extraction
if __name__ == "__main__":

    try:

        file_path = input("Enter PDF file path: ")

        file_path = file_path.strip().strip('"')

        with open(file_path, "rb") as file:
            file_bytes = file.read(MAX_FILE_SIZE + 1)

        result = extract_pdf_text(file_bytes)

        print("\nPDF extracted successfully!")

        print("\nExtracted text:\n")

        print(result)

        print("\nTotal characters:", len(result))

    except Exception as e:

        print("\nError:", type(e).__name__)
        print(str(e))
