"""Pydantic validation for incoming HTTP JSON."""
from pydantic import BaseModel, Field


class IngredientCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class RecipeWrite(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str = ""
    cooking_time: int = Field(default=0, ge=0)
    instructions: str = ""
    ingredients: list[str] = Field(min_length=1)


class RecommendRequest(BaseModel):
    ingredients: list[str] = Field(min_length=1)
