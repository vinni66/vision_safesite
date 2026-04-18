from pypdf import PdfReader
import os

def main():
    pdf_path = "Project Synopsis Format.pdf"
    if not os.path.exists(pdf_path):
        print("File not found.")
        return

    try:
        reader = PdfReader(pdf_path)
        print(f"Number of pages: {len(reader.pages)}")
        
        full_text = ""
        for i, page in enumerate(reader.pages):
            print(f"--- Page {i+1} ---")
            text = page.extract_text(extraction_mode="layout")
            print(text)
            print("----------------")
    except Exception as e:
        print(f"Error reading PDF: {e}")

if __name__ == "__main__":
    main()
