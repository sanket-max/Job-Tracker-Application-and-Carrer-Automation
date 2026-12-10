from pydantic import BaseModel

class ParseJDRequest(BaseModel):
    raw_text: str

class FollowUpRequest(BaseModel):
    application_id: int