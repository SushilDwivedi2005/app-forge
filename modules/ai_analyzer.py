
import os
import json
import time

from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=api_key)


class ProjectRequirements(BaseModel):
    project_name: str
    project_description: str
    user_roles: list[str]
    core_features: list[str]
    suggested_backend: str
    suggested_frontend: str
    suggested_database: str
    additional_requirements: list[str]


# Gemini API retry function
def generate_with_retry(prompt, max_retries=3):

    for attempt in range(max_retries):

        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config={"response_mime_type": "application/json"}
            )

            return response

        except Exception as error:

            if attempt == max_retries - 1:
                raise

            wait_time = 2 ** (attempt + 1)

            print(f"Gemini request failed: {error}")
            print(f"Retrying in {wait_time} seconds...")

            time.sleep(wait_time)


# Requirement analyzer
def analyze_requirements(document_text):

    prompt = f"""
    Analyze the following software project requirements.

    Extract the project information and return valid JSON
    containing these fields:

    - project_name
    - project_description
    - user_roles
    - core_features
    - suggested_backend
    - suggested_frontend
    - suggested_database
    - additional_requirements

    Do not invent requirements.
    If a technology is not specified, suggest an appropriate one
    and clearly identify it as a suggestion.

    Return JSON only.

    PROJECT DOCUMENT:
    {document_text}
    """

    response = generate_with_retry(prompt)

    result = json.loads(response.text)

    validated_result = ProjectRequirements.model_validate(result)

    return validated_result
