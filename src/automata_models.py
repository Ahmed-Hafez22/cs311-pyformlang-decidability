"""CS311 formal-language automata constructors using ``pyformlang``.

Uses ``pyformlang.finite_automaton`` (``DeterministicFiniteAutomaton``,
``NondeterministicFiniteAutomaton``, ``EpsilonNFA``, ``State``, ``Symbol``,
``Epsilon``) and ``pyformlang.regular_expression`` (``Regex``) to model classic
CS311 regular-language examples and conversion pipelines.
"""

from __future__ import annotations

from pyformlang.finite_automaton import (
    DeterministicFiniteAutomaton,
    Epsilon,
    EpsilonNFA,
    NondeterministicFiniteAutomaton,
    State,
    Symbol,
)
from pyformlang.regular_expression import Regex


def build_ends_with_01_dfa() -> DeterministicFiniteAutomaton:
    """Build a 3-state complete DFA for L = {w in {0, 1}* | w ends in 01}."""
    dfa = DeterministicFiniteAutomaton()
    q0, q1, q2 = State("q0"), State("q1"), State("q2")
    s0, s1 = Symbol("0"), Symbol("1")

    dfa.add_start_state(q0)
    dfa.add_final_state(q2)
    dfa.add_transitions(
        [
            (q0, s0, q1),
            (q0, s1, q0),
            (q1, s0, q1),
            (q1, s1, q2),
            (q2, s0, q1),
            (q2, s1, q0),
        ]
    )
    return dfa


def build_even_ones_minimal_dfa() -> DeterministicFiniteAutomaton:
    """Build the minimal 2-state DFA for {w in {0, 1}* | count_1(w) is even}."""
    dfa = DeterministicFiniteAutomaton()
    even, odd = State("even"), State("odd")
    s0, s1 = Symbol("0"), Symbol("1")

    dfa.add_start_state(even)
    dfa.add_final_state(even)
    dfa.add_transitions(
        [
            (even, s0, even),
            (even, s1, odd),
            (odd, s0, odd),
            (odd, s1, even),
        ]
    )
    return dfa


def build_even_ones_unminimized_dfa() -> DeterministicFiniteAutomaton:
    """Build an unminimized 4-state DFA for {w in {0, 1}* | count_1(w) is even}.

    Tracks parity of '1's alongside parity of '0's so that two states represent
    even '1's (both accepting) and two represent odd '1's (both rejecting).
    """
    dfa = DeterministicFiniteAutomaton()
    e_e = State("even1_even0")
    e_o = State("even1_odd0")
    o_e = State("odd1_even0")
    o_o = State("odd1_odd0")
    s0, s1 = Symbol("0"), Symbol("1")

    dfa.add_start_state(e_e)
    dfa.add_final_state(e_e)
    dfa.add_final_state(e_o)
    dfa.add_transitions(
        [
            (e_e, s0, e_o),
            (e_e, s1, o_e),
            (e_o, s0, e_e),
            (e_o, s1, o_o),
            (o_e, s0, o_o),
            (o_e, s1, e_e),
            (o_o, s0, o_e),
            (o_o, s1, e_o),
        ]
    )
    return dfa


def build_regex_determinization_pipeline(
    pattern: str = "(0|1)* 0 1",
) -> tuple[Regex, EpsilonNFA, DeterministicFiniteAutomaton, DeterministicFiniteAutomaton]:
    """Execute Regex -> EpsilonNFA -> DFA -> Minimized DFA via Pyformlang.

    Note: Pyformlang treats space-separated tokens as concatenated symbols, so
    ``"(0|1)* 0 1"`` denotes all binary strings over {0, 1} ending in ``01``.
    """
    regex = Regex(pattern)
    enfa = regex.to_epsilon_nfa()
    dfa = enfa.to_deterministic()
    minimized_dfa = dfa.minimize()
    return regex, enfa, dfa, minimized_dfa


def build_contains_101_nfa() -> NondeterministicFiniteAutomaton:
    """Build a 4-state NFA for L = {w in {0, 1}* | w contains substring 101}."""
    nfa = NondeterministicFiniteAutomaton()
    n0, n1, n2, n3 = State("n0"), State("n1"), State("n2"), State("n3")
    s0, s1 = Symbol("0"), Symbol("1")

    nfa.add_start_state(n0)
    nfa.add_final_state(n3)
    nfa.add_transitions(
        [
            (n0, s0, n0),
            (n0, s1, n0),
            (n0, s1, n1),
            (n1, s0, n2),
            (n2, s1, n3),
            (n3, s0, n3),
            (n3, s1, n3),
        ]
    )
    return nfa


def build_a_star_b_star_enfa() -> EpsilonNFA:
    """Build an EpsilonNFA for a*b* explicitly using Pyformlang's Epsilon()."""
    enfa = EpsilonNFA()
    q0, q1 = State("q0"), State("q1")
    a, b, eps = Symbol("a"), Symbol("b"), Epsilon()

    enfa.add_start_state(q0)
    enfa.add_final_state(q1)
    enfa.add_transitions(
        [
            (q0, a, q0),
            (q0, eps, q1),
            (q1, b, q1),
        ]
    )
    return enfa


def build_empty_unreachable_dfa() -> DeterministicFiniteAutomaton:
    """Build a DFA with L(D) = empty set (all final states unreachable from q0)."""
    dfa = DeterministicFiniteAutomaton()
    q0, q1, q_dead = State("q0"), State("q1"), State("q_unreachable")
    s0, s1 = Symbol("0"), Symbol("1")

    dfa.add_start_state(q0)
    dfa.add_final_state(q_dead)
    dfa.add_transitions(
        [
            (q0, s0, q1),
            (q0, s1, q0),
            (q1, s0, q1),
            (q1, s1, q0),
            (q_dead, s0, q_dead),
            (q_dead, s1, q_dead),
        ]
    )
    return dfa


def build_partial_01_dfa() -> DeterministicFiniteAutomaton:
    """Build a partial DFA accepting only ['0', '1'] (omits rejecting transitions)."""
    dfa = DeterministicFiniteAutomaton()
    p0, p1, p2 = State("p0"), State("p1"), State("p2")
    s0, s1 = Symbol("0"), Symbol("1")

    dfa.add_start_state(p0)
    dfa.add_final_state(p2)
    dfa.add_transitions(
        [
            (p0, s0, p1),
            (p1, s1, p2),
        ]
    )
    return dfa
