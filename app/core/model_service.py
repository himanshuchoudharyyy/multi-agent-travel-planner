
import asyncio
import os

from dotenv import load_dotenv
from google import genai
from google.genai.errors import APIError


load_dotenv()

PRIMARY_MODEL = os.getenv("GEMINI_MODEL")
FALLBACK_MODEL = os.getenv("GEMINI_FALLBACK_MODEL")
API_KEY = os.getenv("GEMINI_API_KEY")


class ModelService:

    def __init__(self):
        if not API_KEY:
            raise ValueError("GEMINI_API_KEY is missing")

        if not PRIMARY_MODEL or not FALLBACK_MODEL:
            raise ValueError("Gemini model configuration is missing")

        self.client = genai.Client(api_key=API_KEY)

    async def generate(
        self,
        prompt: str,
        response_mime_type: str | None = None
    ) -> str:

        config = None

        if response_mime_type:
            config = {
                "response_mime_type": response_mime_type
            }

        try:
            response = await asyncio.to_thread(
                self.client.models.generate_content,
                model=PRIMARY_MODEL,
                contents=prompt,
                config=config
            )

            if not response.text:
                raise RuntimeError("Gemini returned an empty response")

            return response.text

        except APIError as primary_error:
            print(f"Primary model failed: {primary_error}")
            print("Switching to fallback model...")

            try:
                response = await asyncio.to_thread(
                    self.client.models.generate_content,
                    model=FALLBACK_MODEL,
                    contents=prompt,
                    config=config
                )

                if not response.text:
                    raise RuntimeError(
                        "Fallback model returned an empty response"
                    )

                return response.text

            except APIError as fallback_error:
                raise RuntimeError(
                    "Both Gemini models failed"
                ) from fallback_error
