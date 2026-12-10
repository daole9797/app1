from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ResourceCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)
    url: str = Field(min_length=1, max_length=2048)
    category: str = Field(default="general", min_length=1, max_length=50)
    description: str | None = Field(default=None, max_length=2000)

    @field_validator("url")
    @classmethod
    def url_must_be_http(cls, v: str) -> str:
        # Chặn javascript:, data: ... chỉ cho phép http/https
        if not v.lower().startswith(("http://", "https://")):
            raise ValueError("URL must start with http:// or https://")
        return v

    @field_validator("category")
    @classmethod
    def category_lower(cls, v: str) -> str:
        return v.lower()


class ResourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    url: str
    category: str
    description: str | None
    created_at: datetime