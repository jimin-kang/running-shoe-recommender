import math
from dataclasses import dataclass


@dataclass
class FeatureStats:
    """
    Stats to compute for each shoe feature used in the recommendation score.
    """
    mean: float
    std: float
    min: float
    max: float
    
    def __eq__(self, other):
        if not isinstance(other, FeatureStats):
            return False        
        rel_tol=1e-5
        return math.isclose(self.mean, other.mean, rel_tol=rel_tol) and math.isclose(self.std, other.std, rel_tol=rel_tol) and math.isclose(self.min, other.min, rel_tol=rel_tol) and math.isclose(self.max, other.max, rel_tol=rel_tol)


@dataclass
class ShoeFeatureStats:
    """
    Shoe features to compute stats for.
    
    These features will be used when computing recommendation scores.
    """
    weight_g: FeatureStats
    forefoot_stack_mm: FeatureStats
    heel_stack_mm: FeatureStats
    
    def __eq__(self, other):
        if not isinstance(other, ShoeFeatureStats):
            return False        
        return self.weight_g == other.weight_g and self.forefoot_stack_mm == other.forefoot_stack_mm and self.heel_stack_mm == other.heel_stack_mm