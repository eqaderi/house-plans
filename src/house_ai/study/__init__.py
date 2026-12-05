"""Judge hand-made design studies against the owner's targets (ADR 0036).

Reads a :class:`~house_ai.domain.study.StudyExport` and
:class:`~house_ai.domain.study.DesignTargets` and nothing else: no study code, no
project store. Exploratory by definition; a report here passes no gate.
"""

from .feasibility import FeasibilitySheet, feasibility
from .judge import judge
from .measuring import fits_rectangle, measure

__all__ = ["FeasibilitySheet", "feasibility", "fits_rectangle", "judge", "measure"]
