from pydantic import BaseModel

class TagCreate(BaseModel):
    name: str

class TagUpdate(BaseModel):
    name: str

class TagResponse(BaseModel):
    id: str
    name: str

    class Config:
        from_attributes = True

class AttributeKeyCreate(BaseModel):
    key: str

class AttributeKeyResponse(BaseModel):
    id: str
    key: str
