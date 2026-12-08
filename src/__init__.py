"""CS311 Phase 2 package built on Pyformlang.

Provides classic finite-automaton constructors (``src.automata_models``) and
explicit implementations of Core Algorithm (1): DFA Emptiness Decision
(``E_DFA`` via BFS reachability) and Core Algorithm (2): DFA Equivalence
Decision (``EQ_DFA`` via Product Construction + Symmetric Difference) in
``src.core_algorithms``.
"""

from src.automata_models import (
    build_a_star_b_star_enfa,
    build_contains_101_nfa,
    build_empty_unreachable_dfa,
    build_ends_with_01_dfa,
    build_even_ones_minimal_dfa,
    build_even_ones_unminimized_dfa,
    build_partial_01_dfa,
    build_regex_determinization_pipeline,
)
from src.core_algorithms import (
    build_symmetric_difference_dfa,
    complete_dfa_over_alphabet,
    decide_dfa_emptiness,
    decide_dfa_equivalence,
)

__all__ = [
    "build_ends_with_01_dfa",
    "build_even_ones_minimal_dfa",
    "build_even_ones_unminimized_dfa",
    "build_regex_determinization_pipeline",
    "build_contains_101_nfa",
    "build_a_star_b_star_enfa",
    "build_empty_unreachable_dfa",
    "build_partial_01_dfa",
    "complete_dfa_over_alphabet",
    "build_symmetric_difference_dfa",
    "decide_dfa_emptiness",
    "decide_dfa_equivalence",
]
