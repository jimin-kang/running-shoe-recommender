"""
Models for user shoe preferences.
"""

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

from shoe_recommender.database.models.shoe import (
    CushionLevel,
    Plate,
    Responsiveness,
    UseCase,
)

T = TypeVar("T")

class TraitPreference(BaseModel, Generic[T]):
    """
    Represents a preference for a single shoe trait.
    """
    value: T = Field(description="The user's desired value for the shoe trait.")
    importance: float = Field(description="The importance of this trait (i.e. how heavily this trait should influence recommendations).", ge=0, le=1)
    constraint: bool = Field(default=False, description="Whether this preference is a hard constraint.")
    
class NumericTraitPreference(TraitPreference[float]):
    """Characteristics specific to shoe traits that are numeric."""
    less_than: float | None = Field(default=None, description="The maximum value the user would accept for this trait.")
    greater_than: float | None = Field(default=None, description="The minimum value the user would accept for this trait.")
    equal_to: float | None = Field(default=None, description="The value the shoe trait must match for the user to accept the shoe.")

class CategoricalTraitPreference(TraitPreference, Generic[T]):
    """Characteristics specific to shoe traits that are categorical."""

class PreferenceRequest(BaseModel):
    weight_g: NumericTraitPreference 
    forefoot_stack_mm: NumericTraitPreference 
    heel_stack_mm: NumericTraitPreference
    
    plate: CategoricalTraitPreference[Plate]
    cushion: CategoricalTraitPreference[CushionLevel]
    responsiveness: CategoricalTraitPreference[Responsiveness]
    use_case: CategoricalTraitPreference[UseCase]
    