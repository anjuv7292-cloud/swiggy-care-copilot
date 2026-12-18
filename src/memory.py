
"""Conversation memory for Swiggy Care Copilot."""

import re

import numpy as np


MAX_CONTEXT_TOKENS = 150
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


class Memory:
    """Manage conversation history, key facts and vector-based recall."""

    def __init__(self):
        self.buffer = []
        self.key_facts = {}
        self.vector_memory = []
        self.turn_number = 0
        self.view_tokens = 0
        self.view_dropped = 0
        self._embedding_model = None

    def _get_embedding_model(self):
        """Load the sentence embedding model only when needed."""
        if self._embedding_model is None:
            from sentence_transformers import SentenceTransformer

            self._embedding_model = SentenceTransformer(
                EMBEDDING_MODEL
            )

        return self._embedding_model

    def _update_key_facts(self, text):
        """Extract customer name, city and most recent order ID."""

        name_match = re.search(
            r"\b(?i:I am|I'm|My name is)\s+([A-Z][a-zA-Z]+)",
            text
        )

        if name_match:
            self.key_facts["customer_name"] = name_match.group(1)

        city_match = re.search(
            r"\b(?i:from)\s+([A-Z][A-Za-z]*(?: [A-Z][A-Za-z]*)*)",
            text
        )

        if city_match:
            self.key_facts["city"] = city_match.group(1).strip()

        order_match = re.search(
            r"\bORD\d{6}\b",
            text,
            re.IGNORECASE
        )

        if order_match:
            self.key_facts["last_order_id"] = order_match.group(0).upper()

    def add_turn(self, role, text):
        """Store a conversation turn and embed user messages."""

        if role not in ("user", "AI"):
            raise ValueError("Role must be 'user' or 'AI'.")

        if not isinstance(text, str):
            raise TypeError("Conversation text must be a string.")

        self.buffer.append({
            "role": role,
            "text": text
        })

        if role == "user":
            self.turn_number += 1

            self._update_key_facts(text)

            embedding = self._get_embedding_model().encode(
                [text],
                convert_to_numpy=True
            )[0]

            self.vector_memory.append({
                "turn_number": self.turn_number,
                "text": text,
                "embedding": np.asarray(embedding, dtype=np.float32)
            })

    def history_for_prompt(self):
        """Return the most recent conversation turns within 150 words."""

        selected = []
        token_count = 0

        for turn in reversed(self.buffer):
            formatted = f"{turn['role']}: {turn['text']}"
            words = len(formatted.split())

            if token_count + words > MAX_CONTEXT_TOKENS:
                break

            selected.append(formatted)
            token_count += words

        self.view_tokens = token_count
        self.view_dropped = len(self.buffer) - len(selected)
        selected.reverse()

        return "\n".join(selected)

    def recall(self, query, k=2):
        """Retrieve the k most similar earlier user messages."""

        if not self.vector_memory:
            return []

        query_embedding = self._get_embedding_model().encode(
            [query],
            convert_to_numpy=True
        )[0]

        query_embedding = np.asarray(
            query_embedding,
            dtype=np.float32
        )

        query_norm = np.linalg.norm(query_embedding)

        scored_results = []

        for item in self.vector_memory:
            stored_embedding = item["embedding"]

            denominator = (
                query_norm * np.linalg.norm(stored_embedding)
            )

            similarity = (
                float(np.dot(query_embedding, stored_embedding) / denominator)
                if denominator > 0
                else 0.0
            )

            scored_results.append({
                "turn_number": item["turn_number"],
                "text": item["text"],
                "similarity": similarity
            })

        scored_results.sort(
            key=lambda item: item["similarity"],
            reverse=True
        )

        return scored_results[:k]
