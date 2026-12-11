"""Single-agent request routing for chat, PDFs, and web search."""

import re

# Importing prompts
from agent.prompts import (
    EXPLANATION_SYSTEM_PROMPT,
    GENERAL_SYSTEM_PROMPT,
    PDF_SYSTEM_PROMPT,
    WEB_SYSTEM_PROMPT,
    question_prompt,
)
# Importing tools
from agent.tools import (
    asks_for_explanation,
    asks_for_pdf_reference,
    asks_for_questions,
    needs_web_search,
)
# Importing agent
from llm.client import LLMClient
from search.web_search import search_web


class EduAskAgent:
    """
        Choose a simple appropriate tool and ask the configured large language model (LLM) for an answer.
    """

    def __init__(self, retriever):
        """
            Create the agent.
            Args:
                retriever: PDFRetriever used to find uploaded-document content.
        """
        self.retriever = retriever
        self.llm = LLMClient()
        self.history = []

    def new_chat(self):
        """
            Only chat converstaion history will be delete; PDFs remain indexed.
        """
        self.history = []

    def answer(self, message, difficulty="Medium", question_count=5, document_name=None):
        """
            Route a student message and return an educational response.
            Args:
                message: Student's text.
                difficulty: Selected the difficulty level
                question_count: Default number of generated questions.
            Returns:
                Assistant response text.
        """
        if needs_web_search(message):
            return self._web_answer(message)
        if asks_for_questions(message):
            if not document_name:
                return "Please upload and select a PDF first so I can generate questions from it."
            chunks = self.retriever.get_pdf_chunks(document_name)
            count_match = re.search(r"\b(\d+)\s+(?:study\s+)?questions?\b", message)
            if count_match:
                digits = count_match.group(1)
                count = int(digits) if len(digits) <= 2 else 20
            else:
                count = question_count
            count = max(1, min(count, 20))
            if not chunks:
                return "I could not find readable content in the selected PDF to generate questions from."
            context = self._study_context(chunks)
            response = self.llm.ask([
                {"role": "system", "content": PDF_SYSTEM_PROMPT},
                {"role": "user", "content": question_prompt(context, difficulty, count)},
            ], temperature=0.4)

        elif asks_for_explanation(message):
            chunks = self.retriever.retrieve(message, source=document_name) if document_name else []
            messages = [{"role": "system", "content": EXPLANATION_SYSTEM_PROMPT}]
            messages.extend(self.history[-8:])
            if chunks:
                messages.append({
                    "role": "user",
                    "content": (
                        f"Student's topic/question: {message}\n\n"
                        f"Optional PDF reference passages:\n{self._format_context(chunks)}"
                    ),
                })
            else:
                messages.append({"role": "user", "content": message})
            response = self.llm.ask(messages)

        elif asks_for_pdf_reference(message):
            chunks = self.retriever.retrieve(message, source=document_name) if document_name else []
            if not chunks:
                if not document_name:
                    return "Please upload and select a PDF so I can answer from that document."
                return "I could not find a matching passage in the selected PDF. Try using words from the document."
            response = self.llm.ask([
                {"role": "system", "content": PDF_SYSTEM_PROMPT},
                {"role": "user", "content": f"PDF passages:\n{self._format_context(chunks)}\n\nStudent question: {message}"},
            ])

        else:
            messages = [{"role": "system", "content": GENERAL_SYSTEM_PROMPT}]
            messages.extend(self.history[-8:])
            messages.append({"role": "user", "content": message})
            response = self.llm.ask(messages)
        self.history.extend([{"role": "user", "content": message}, {"role": "assistant", "content": response}])
        return response

    def _web_answer(self, message):
        """Search online, then ask the local model to summarize the results."""
        try:
            results = search_web(message)
        except RuntimeError as error:
            return f"I could not search the web. Check your Internet connection and try again. {error}"
        if not results:
            return "I could not find usable web results for that search. Try changing the search words."
        return self.llm.ask([
            {"role": "system", "content": WEB_SYSTEM_PROMPT},
            {"role": "user", "content": f"Question: {message}\n\nWeb results:\n{results}"},
        ])

    @staticmethod
    def _format_context(chunks):
        """Format retrieved chunks with source metadata for an LLM prompt."""
        return "\n\n".join(f"[{item['source']}, page {item['page']}]\n{item['text']}" for item in chunks)

    def _study_context(self, chunks):
        """Select document-wide passages without adding serial LLM requests.

        Long documents are sampled evenly in page order. The question-generation
        call can then cover the document in one request instead of first making
        one slow summarization request per batch of chunks.
        """
        if len(chunks) > 12:
            last_index = len(chunks) - 1
            chunks = [chunks[round(index * last_index / 11)] for index in range(12)]
        return self._format_context(chunks)
