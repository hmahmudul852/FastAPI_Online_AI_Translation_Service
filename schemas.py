# Making sure the data coming from the front end is validated
"""
I always insist on using schemas to have full control of the data flow from fe -> be.
"""



# schemas.py

from pydantic import BaseModel

class TranslationRequestSchema(BaseModel):
    """
    Pydantic schema used to validate incoming JSON requests for the /translate endpoint.
    Ensures that the client provides 'text' (the source text) and 'languages' (target languages).
    """
    text: str
    languages: str

    class Config:
        schema_extra = {
            "example": {
                "text": "Hello, world!",
                "languages": "english, german, russian"
            }
        }
