"""Local PDF text storage and simple word-matching search."""

import json
import os
import re
import shutil

from pdf.loader import extract_pages_from_pdf
from pdf.splitter import split_text
from utils.config import PDF_FOLDER, PDF_INDEX_PATH, ensure_data_folders


STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "can", "do", "for",
    "from", "how", "i", "in", "is", "it", "me", "of", "on", "or",
    "the", "this", "to", "what", "when", "where", "which", "who",
    "why", "with", "you",
}


class PDFRetriever:
    """Save PDF passages locally and find relevant ones using shared words."""

    def __init__(self):
        """Load the local text index or rebuild it from saved PDFs."""
        ensure_data_folders()
        if os.path.isfile(PDF_INDEX_PATH):
            try:
                with open(PDF_INDEX_PATH, "r", encoding="utf-8") as index_file:
                    chunks = json.load(index_file)
                if not isinstance(chunks, list) or any(
                    not isinstance(item, dict)
                    or not isinstance(item.get("text"), str)
                    or not isinstance(item.get("source"), str)
                    or not isinstance(item.get("page"), int)
                    for item in chunks
                ):
                    raise ValueError("PDF index has an unexpected format")
                self.chunks = chunks
            except (OSError, json.JSONDecodeError, ValueError):
                self.chunks = []
                self._index_saved_pdfs()
                self._save_index()
        else:
            self.chunks = []
            self._index_saved_pdfs()
            self._save_index()

    def add_pdf(self, file_path):
        """Extract a PDF, save a local copy, and store its text chunks."""
        filename = os.path.basename(file_path)
        stored_path = os.path.join(PDF_FOLDER, filename)
        new_chunks = []

        for page_data in extract_pages_from_pdf(file_path):
            for chunk in split_text(page_data["text"]):
                new_chunks.append({
                    "text": chunk,
                    "source": filename,
                    "page": page_data["page"],
                })

        if not new_chunks:
            raise ValueError("No usable text was found in this PDF.")
        if os.path.abspath(file_path) != os.path.abspath(stored_path):
            shutil.copy2(file_path, stored_path)

        self.chunks = [item for item in self.chunks if item["source"] != filename]
        self.chunks.extend(new_chunks)
        self._save_index()
        return filename

    def retrieve(self, question, count=4, source=None):
        """Return chunks that share the most useful words with the question."""
        question_words = self._keywords(question)
        if not question_words:
            return []

        matches = []
        for item in self.chunks:
            if source and item["source"] != source:
                continue
            overlap = question_words & self._keywords(item["text"])
            if overlap:
                matches.append((len(overlap), item))

        matches.sort(key=lambda match: (-match[0], match[1]["page"]))
        return [item for _, item in matches[:count]]

    def get_pdf_chunks(self, filename):
        """Return every indexed chunk for one PDF in page order."""
        items = [item for item in self.chunks if item["source"] == filename]
        return sorted(items, key=lambda item: item["page"])

    def list_pdfs(self):
        """Return unique PDF names currently stored in the local index."""
        return sorted({item["source"] for item in self.chunks})

    def remove_pdf(self, filename, delete_file=False):
        """Remove a PDF's text index and optionally its local PDF copy."""
        self.chunks = [item for item in self.chunks if item["source"] != filename]
        self._save_index()
        if delete_file:
            stored_path = os.path.join(PDF_FOLDER, os.path.basename(filename))
            if os.path.isfile(stored_path):
                os.remove(stored_path)

    def _index_saved_pdfs(self):
        """Rebuild the text index from PDFs saved by the older app version."""
        for filename in os.listdir(PDF_FOLDER):
            if not filename.lower().endswith(".pdf"):
                continue
            file_path = os.path.join(PDF_FOLDER, filename)
            try:
                for page_data in extract_pages_from_pdf(file_path):
                    for chunk in split_text(page_data["text"]):
                        self.chunks.append({
                            "text": chunk,
                            "source": filename,
                            "page": page_data["page"],
                        })
            except ValueError:
                continue

    def _save_index(self):
        """Write the small text index to a local JSON file."""
        with open(PDF_INDEX_PATH, "w", encoding="utf-8") as index_file:
            json.dump(self.chunks, index_file, ensure_ascii=False, indent=2)

    @staticmethod
    def _keywords(text):
        """Return useful lowercase words for simple passage matching."""
        words = set(re.findall(r"\w+", text.lower()))
        return {word for word in words if len(word) > 1 and word not in STOP_WORDS}
