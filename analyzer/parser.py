class ParserError(Exception):
    """Raised when a file cannot be parsed."""
    pass


def extract_text(file_path: str, file_extension: str) -> str:
    """Extract text from PDF or DOCX. Raises ParserError on failure."""
    ext = file_extension.lower().lstrip(".")

    if ext == "pdf":
        try:
            import pdfplumber
            with pdfplumber.open(file_path) as pdf:
                pages = []
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        pages.append(text)
            return "\n".join(pages)
        except Exception as e:
            raise ParserError(f"Failed to extract text from PDF '{file_path}': {e}") from e

    elif ext == "docx":
        try:
            import docx
            document = docx.Document(file_path)
            paragraphs = [para.text for para in document.paragraphs]
            return "\n".join(paragraphs)
        except Exception as e:
            raise ParserError(f"Failed to extract text from DOCX '{file_path}': {e}") from e

    else:
        raise ParserError(
            f"Unsupported file extension '.{ext}'. Accepted formats: .pdf, .docx"
        )
