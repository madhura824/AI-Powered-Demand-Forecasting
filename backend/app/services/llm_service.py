# from app.infrastructure.llm.groq_client import GroqClient


# class LLMService:

#     def __init__(self):
#         self.client = GroqClient()

#     def generate(self, prompt: str) -> str:
#         return self.client.generate(prompt)

import time
import threading
from collections import deque

from app.infrastructure.llm.groq_client import GroqClient


class LLMService:

    # Rate limits
    MAX_REQUESTS_PER_MINUTE = 20
    MAX_TOKENS_PER_MINUTE = 50_000

    # Rough token estimation
    CHARS_PER_TOKEN = 4

    def __init__(self):

        self.client = GroqClient()

        # Store timestamps of recent requests
        self.request_timestamps = deque()

        # Store token usage:
        # (timestamp, token_count)
        self.token_usage = deque()

        # Statistics
        self.total_requests = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0

        # Thread safety
        self.lock = threading.Lock()

    # ---------------------------------------------------------
    # Token estimation
    # ---------------------------------------------------------

    def _estimate_tokens(self, text: str) -> int:

        if not text:
            return 0

        return max(
            1,
            len(text) // self.CHARS_PER_TOKEN
        )

    # ---------------------------------------------------------
    # Remove expired rate-limit records
    # ---------------------------------------------------------

    def _cleanup(self):

        current_time = time.time()

        # Keep only requests from the last 60 seconds
        while (
            self.request_timestamps
            and current_time - self.request_timestamps[0] >= 60
        ):
            self.request_timestamps.popleft()

        # Keep only token usage from last 60 seconds
        while (
            self.token_usage
            and current_time - self.token_usage[0][0] >= 60
        ):
            self.token_usage.popleft()

    # ---------------------------------------------------------
    # Rate limiter
    # ---------------------------------------------------------

    def _wait_for_rate_limit(
        self,
        estimated_tokens: int
    ):

        while True:

            with self.lock:

                self._cleanup()

                current_time = time.time()

                requests_in_window = len(
                    self.request_timestamps
                )

                tokens_in_window = sum(
                    tokens
                    for _, tokens in self.token_usage
                )

                requests_available = (
                    requests_in_window
                    < self.MAX_REQUESTS_PER_MINUTE
                )

                tokens_available = (
                    tokens_in_window + estimated_tokens
                    <= self.MAX_TOKENS_PER_MINUTE
                )

                if (
                    requests_available
                    and tokens_available
                ):

                    self.request_timestamps.append(
                        current_time
                    )

                    self.token_usage.append(
                        (
                            current_time,
                            estimated_tokens
                        )
                    )

                    return

                # Calculate how long we should wait
                wait_times = []

                if not requests_available:

                    oldest_request = (
                        self.request_timestamps[0]
                    )

                    wait_times.append(
                        60 - (
                            current_time
                            - oldest_request
                        )
                    )

                if not tokens_available:

                    oldest_token_timestamp = (
                        self.token_usage[0][0]
                    )

                    wait_times.append(
                        60 - (
                            current_time
                            - oldest_token_timestamp
                        )
                    )

                wait_time = max(
                    0.1,
                    min(wait_times)
                )

            time.sleep(wait_time)

    # ---------------------------------------------------------
    # Generate
    # ---------------------------------------------------------

    def generate(self, prompt: str) -> str:

        estimated_input_tokens = (
            self._estimate_tokens(prompt)
        )

        # Apply rate limiting before making API call
        self._wait_for_rate_limit(
            estimated_input_tokens
        )

        # Call Groq
        response = self.client.generate(
            prompt
        )

        # Estimate output tokens
        estimated_output_tokens = (
            self._estimate_tokens(response)
        )

        # Update statistics
        with self.lock:

            self.total_requests += 1

            self.total_input_tokens += (
                estimated_input_tokens
            )

            self.total_output_tokens += (
                estimated_output_tokens
            )

        # IMPORTANT:
        # Return remains exactly the same:
        # str
        return response

    # ---------------------------------------------------------
    # Usage statistics
    # ---------------------------------------------------------

    def get_usage_stats(self) -> dict:

        with self.lock:

            return {
                "total_requests": self.total_requests,
                "total_input_tokens": (
                    self.total_input_tokens
                ),
                "total_output_tokens": (
                    self.total_output_tokens
                ),
                "total_tokens": (
                    self.total_input_tokens
                    + self.total_output_tokens
                )
            }