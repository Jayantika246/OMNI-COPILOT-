from pydantic import BaseModel


class IntegrationResponse(BaseModel):
    id: int
    provider: str
    connected: bool
    scope: str

    class Config:
        from_attributes = True
