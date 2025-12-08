from pydantic import BaseModel

class ContentOptions(BaseModel):
    options: list[dict]

class GameContentDto(BaseModel):
    data: ContentOptions
    hint: str = ""
    theme: str = ""
    question: str = ""
    explanation: str = ""
    type: str