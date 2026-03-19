"""
Persona Evolver - 智能体人格塑造插件

核心模块
"""

from .persona_core import PersonaCore
from .trait_manager import TraitManager, TraitHistory
from .trait_adjuster import TraitAdjuster
from .memory_handler import MemoryHandler

__version__ = "0.1.0"
__all__ = [
    "PersonaCore",
    "TraitManager",
    "TraitHistory",
    "TraitAdjuster",
    "MemoryHandler",
]

# CLI 入口
__main__ = "persona_evolver.cli"
