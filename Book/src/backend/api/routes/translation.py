from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Literal

router = APIRouter()

# Models
class TranslationRequest(BaseModel):
    text: str
    target_language: Literal["en", "ur"]  # English or Urdu
    source_language: Literal["en", "ur"] = "en"  # Default to English

class TranslationResponse(BaseModel):
    original_text: str
    translated_text: str
    source_language: str
    target_language: str

# Mock translation function - in real implementation this would use OpenAI API
def mock_translate(text: str, target_lang: str, source_lang: str):
    """
    Mock translation function - in real implementation this would call OpenAI API
    """
    if target_lang == "ur":
        # Return a mock Urdu translation
        return f"[Mock Urdu translation of: {text[:50]}...]"
    else:
        # Return a mock English translation
        return f"[Mock English translation of: {text[:50]}...]"

@router.post("/translate", response_model=TranslationResponse, summary="Translate text between English and Urdu")
async def translate_text(request: TranslationRequest):
    """
    Translate text between English and Urdu
    """
    try:
        # In real implementation, this would:
        # 1. Use OpenAI ChatKit/Agents SDK for translation
        # 2. Handle technical terminology appropriately
        # 3. Return properly translated text

        translated_text = mock_translate(
            request.text,
            request.target_language,
            request.source_language
        )

        print(f"Translated from {request.source_language} to {request.target_language}")

        return TranslationResponse(
            original_text=request.text,
            translated_text=translated_text,
            source_language=request.source_language,
            target_language=request.target_language
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class ToggleLanguageRequest(BaseModel):
    content_id: str
    target_language: Literal["en", "ur"]

class ToggleLanguageResponse(BaseModel):
    content_id: str
    language: str
    message: str

@router.post("/toggle-language", response_model=ToggleLanguageResponse, summary="Toggle content language")
async def toggle_language(request: ToggleLanguageRequest):
    """
    Toggle content language preference for a user
    """
    try:
        # In real implementation, this would:
        # 1. Store user's language preference in database
        # 2. Return appropriate content in selected language

        return ToggleLanguageResponse(
            content_id=request.content_id,
            language=request.target_language,
            message=f"Language preference set to {request.target_language}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))