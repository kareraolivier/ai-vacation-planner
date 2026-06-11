import tiktoken
from typing import List


class TokenCounter:
    """Utility to count tokens for LLM calls"""

    def __init__(self, model: str = "gpt-3.5-turbo"):
        self.encoding = tiktoken.encoding_for_model(model)

    def count_tokens(self, text: str) -> int:
        """Count tokens in a text string"""
        return len(self.encoding.encode(text))

    def count_messages_tokens(self, messages: List[dict]) -> int:
        """Count tokens in a chat messages list"""
        tokens = 0
        for message in messages:
            tokens += self.count_tokens(message.get("content", ""))
            # Add overhead for message formatting
            tokens += 4
        return tokens

    def truncate_to_limit(self, text: str, max_tokens: int) -> str:
        """Truncate text to fit within token limit"""
        tokens = self.encoding.encode(text)
        if len(tokens) <= max_tokens:
            return text
        truncated_tokens = tokens[:max_tokens]
        return self.encoding.decode(truncated_tokens)

    def truncate_messages(self, messages: List[dict], max_tokens: int) -> List[dict]:
        """Truncate messages to fit within token limit"""
        truncated_messages = []
        for message in messages:
            truncated_message = {
                "role": message["role"],
                "content": self.truncate_to_limit(message["content"], max_tokens)
            }
            truncated_messages.append(truncated_message)
        return truncated_messages

    def truncate_itinerary(self, itinerary: List[dict], max_tokens: int) -> List[dict]:
        """Truncate itinerary to fit within token limit"""
        truncated_itinerary = []
        for day in itinerary:
            truncated_day = {
                "day": day["day"],
                "activities": self.truncate_to_limit(day["activities"], max_tokens)
            }
            truncated_itinerary.append(truncated_day)
        return truncated_itinerary
