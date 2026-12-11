"""Run a downloaded language model directly inside EduAskAI."""

import os
import re

from utils.config import MODEL_PATH


class LLMClient:
    """Load a local GGUF model and use it to answer chat requests."""

    def __init__(self):
        """Check local setup; load the model only when the first answer is needed."""
        if not os.path.isfile(MODEL_PATH):
            raise ValueError(
                "The local AI model was not found. Download the model file and "
                "place it at: " + MODEL_PATH
            )
        try:
            from llama_cpp import Llama
        except ImportError as error:
            raise RuntimeError(
                "The local AI library is missing. Install the project dependencies "
                "with 'uv sync'."
            ) from error

        self._model_class = Llama
        self.model = None

    def ask(self, messages, temperature=0.3):
        """Generate a response from the local model using chat messages."""
        messages = [dict(message) for message in messages]
        # Qwen3 accepts these inline mode switches in the user prompt. Keep
        # the opt-in marker out of the actual prompt sent to the model.
        user_messages = [
            message for message in messages
            if message.get("role") == "user" and isinstance(message.get("content"), str)
        ]
        latest_user_message = user_messages[-1] if user_messages else None
        use_thinking = False
        for message in user_messages:
            content = message["content"]
            has_thinking_marker = bool(re.search(r"\byes_think\b", content, re.IGNORECASE))
            if message is latest_user_message:
                use_thinking = has_thinking_marker
            message["content"] = re.sub(
                r"\byes_think\b", "", content, flags=re.IGNORECASE
            ).strip()
        if latest_user_message is not None:
            directive = "/think" if use_thinking else "/no_think"
            content = latest_user_message["content"]
            latest_user_message["content"] = f"{directive}\n{content}" if content else directive

        if self.model is None:
            try:
                self.model = self._model_class(
                    model_path=MODEL_PATH,
                    n_ctx=8192,
                    verbose=False,
                )
            except Exception as error:
                raise RuntimeError(
                    "EduAskAI could not load the local model. Check that the GGUF "
                    "file is complete and compatible with llama-cpp-python. "
                    f"Details: {error}"
                ) from error

        try:
            result = self.model.create_chat_completion(
                messages=messages,
                temperature=temperature,
                max_tokens=1500,
            )
            answer = result["choices"][0]["message"]["content"]
            answer = answer or "I could not create a response."
            answer = re.sub(r"</?think>", "", answer, flags=re.IGNORECASE)
            return answer.strip()
        except Exception as error:
            raise RuntimeError(f"Unable to generate a local AI response: {error}") from error
