"""稳定公共入口；实现按职责分别维护。"""
from .engine import apply
from .matching import Coverage, SuffixIndex
from .regional import regional
from .types import drop_rule_types

__all__ = ["apply", "Coverage", "SuffixIndex", "regional", "drop_rule_types"]
