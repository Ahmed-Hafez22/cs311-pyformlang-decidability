"""Interactive CLI demonstration for CS311 Phase 2 (Pyformlang).

Demonstrates:
    1. Finite automata construction & Regex -> EpsilonNFA -> DFA -> Minimize
       pipeline using ``pyformlang``.
    2. Core Algorithm (1): DFA Emptiness Decision (E_DFA via 4-step BFS)
       with shortest witness words and ``dfa.is_empty()`` cross-validation.
    3. Core Algorithm (2): DFA Equivalence Decision (EQ_DFA via Product
       Construction + XOR Symmetric Difference) with shortest counterexamples
       and ``is_equivalent_to()`` cross-validation.
"""

from __future__ import annotations

from pyformlang.finite_automaton import DeterministicFiniteAutomaton, State

from src import (
    build_a_star_b_star_enfa,
    build_contains_101_nfa,
    build_empty_unreachable_dfa,
    build_ends_with_01_dfa,
    build_even_ones_minimal_dfa,
    build_even_ones_unminimized_dfa,
    build_partial_01_dfa,
    build_regex_determinization_pipeline,
    build_symmetric_difference_dfa,
    decide_dfa_emptiness,
    decide_dfa_equivalence,
)


def _fmt_word(word: list[str] | None) -> str:
    """Format a witness/counterexample symbol list for readable terminal output."""
    if word is None:
        return "None"
    return "ε (empty)" if not word else "".join(word)


def _fmt_states(states: set[State], limit: int = 8) -> str:
    """Format a set of Pyformlang State objects deterministically."""
    ordered = sorted((str(st.value) for st in states))
    if len(ordered) > limit:
        shown = ", ".join(ordered[:limit])
        return f"{{{shown}, ... (+{len(ordered) - limit} more)}}"
    return "{" + ", ".join(ordered) + "}"


def _describe_dfa(name: str, dfa: DeterministicFiniteAutomaton) -> None:
    """Print formal 5-tuple summary (Q, Sigma, q_0, F) of a Pyformlang DFA."""
    sigma = sorted(str(sym.value) for sym in dfa.symbols)
    print(f"  [{name}]")
    print(f"    |Q| = {len(dfa.states)}  Q = {_fmt_states(dfa.states)}")
    print(f"    Sigma = {{{', '.join(sigma)}}}")
    print(f"    q_0   = {_fmt_states(dfa.start_states)}")
    print(f"    F     = {_fmt_states(dfa.final_states)}")


def demo_automata_pipeline() -> None:
    """Display classic CS311 automata and Pyformlang's determinization pipeline."""
    print("=" * 74)
    print("PART 1: Pyformlang Finite Automata & Regex-to-Minimized-DFA Pipeline")
    print("=" * 74)

    ends_01 = build_ends_with_01_dfa()
    even_min = build_even_ones_minimal_dfa()
    even_unmin = build_even_ones_unminimized_dfa()
    empty_dfa = build_empty_unreachable_dfa()

    _describe_dfa("Ends in '01' (3-state DFA)", ends_01)
    _describe_dfa("Even number of '1's (Minimal 2-state DFA)", even_min)
    _describe_dfa("Even number of '1's (Unminimized 4-state DFA)", even_unmin)
    _describe_dfa("Empty Language (Unreachable final state)", empty_dfa)

    _, enfa_rx, dfa_rx, min_rx = build_regex_determinization_pipeline("(0|1)* 0 1")
    print("\n  [Regex Determinization Pipeline: Regex('(0|1)* 0 1')]")
    print(
        f"    EpsilonNFA |Q|={len(enfa_rx.states)} -> "
        f"DFA |Q|={len(dfa_rx.states)} -> "
        f"Minimized DFA |Q|={len(min_rx.states)}"
    )
    for sample in [[], ["0"], ["0", "1"], ["1", "0", "1"], ["0", "1", "0"]]:
        print(
            f"    word={_fmt_word(sample):<10} | "
            f"hand_dfa={ends_01.accepts(sample)!s:<5} | "
            f"regex_min_dfa={min_rx.accepts(sample)!s:<5}"
        )

    nfa_101 = build_contains_101_nfa()
    dfa_101 = nfa_101.to_deterministic().minimize()
    enfa_ab = build_a_star_b_star_enfa()
    dfa_ab = enfa_ab.to_deterministic().minimize()
    print("\n  [NFA / EpsilonNFA Conversion via Pyformlang]")
    print(
        f"    contains_101 NFA |Q|={len(nfa_101.states)} -> "
        f"Minimized DFA |Q|={len(dfa_101.states)}"
    )
    print(
        f"    a*b* EpsilonNFA  |Q|={len(enfa_ab.states)} -> "
        f"Minimized DFA |Q|={len(dfa_ab.states)}"
    )


def demo_core_algorithm_1_emptiness() -> None:
    """Demonstrate Core Algorithm (1): DFA Emptiness Decision (E_DFA)."""
    print("\n" + "=" * 74)
    print("PART 2: Core Algorithm (1) — DFA Emptiness Decision (E_DFA via BFS)")
    print("=" * 74)

    cases = [
        ("Even number of '1's (accepts ε)", build_even_ones_minimal_dfa()),
        ("Ends in '01'", build_ends_with_01_dfa()),
        ("Partial DFA for {'01'}", build_partial_01_dfa()),
        ("Unreachable final state DFA", build_empty_unreachable_dfa()),
        ("Empty 0-state/no-final DFA", DeterministicFiniteAutomaton()),
    ]

    for label, dfa in cases:
        empty_flag, witness = decide_dfa_emptiness(dfa)
        builtin_empty = dfa.is_empty()
        print(f"  * {label}:")
        print(
            f"      decide_dfa_emptiness -> empty={empty_flag}, "
            f"witness={_fmt_word(witness)} | pyformlang.is_empty()={builtin_empty}"
        )
        if witness is not None:
            print(f"      acceptance check on witness: dfa.accepts({witness}) = {dfa.accepts(witness)}")


def demo_core_algorithm_2_equivalence() -> None:
    """Demonstrate Core Algorithm (2): DFA Equivalence Decision (EQ_DFA)."""
    print("\n" + "=" * 74)
    print("PART 3: Core Algorithm (2) — DFA Equivalence Decision (EQ_DFA Product)")
    print("=" * 74)

    ends_01 = build_ends_with_01_dfa()
    _, _, dfa_rx, min_rx = build_regex_determinization_pipeline("(0|1)* 0 1")
    even_min = build_even_ones_minimal_dfa()
    even_unmin = build_even_ones_unminimized_dfa()
    partial_01 = build_partial_01_dfa()
    dfa_101 = build_contains_101_nfa().to_deterministic().minimize()
    empty_dfa = build_empty_unreachable_dfa()

    pairs = [
        ("Minimal 'even 1s' (2 states) vs. Unminimized 'even 1s' (4 states)", even_min, even_unmin, True),
        ("Hand-crafted 'ends in 01' vs. Regex-determinized '(0|1)* 0 1'", ends_01, dfa_rx, True),
        ("Hand-crafted 'ends in 01' vs. Regex-minimized '(0|1)* 0 1'", ends_01, min_rx, True),
        ("Partial DFA {'01'} vs. 'ends in 01'", partial_01, ends_01, False),
        ("'ends in 01' vs. 'contains 101'", ends_01, dfa_101, True),
        ("Unreachable-final empty DFA vs. Empty DFA()", empty_dfa, DeterministicFiniteAutomaton(), False),
    ]

    for title, d1, d2, direct_builtin_comparable in pairs:
        product = build_symmetric_difference_dfa(d1, d2)
        equiv, counterexample = decide_dfa_equivalence(d1, d2)
        print(f"  * {title}:")
        print(
            f"      Product D1 x D2: |Q|={len(product.states)}, "
            f"|F_xor|={len(product.final_states)}"
        )
        print(
            f"      decide_dfa_equivalence -> equivalent={equiv}, "
            f"counterexample={_fmt_word(counterexample)}"
        )
        if direct_builtin_comparable:
            print(f"      pyformlang d1.is_equivalent_to(d2) -> {d1.is_equivalent_to(d2)}")
        if counterexample is not None:
            print(
                f"      Verification: d1.accepts({counterexample})={d1.accepts(counterexample)}, "
                f"d2.accepts({counterexample})={d2.accepts(counterexample)}"
            )


def main() -> None:
    """Run all CS311 demonstrations."""
    demo_automata_pipeline()
    demo_core_algorithm_1_emptiness()
    demo_core_algorithm_2_equivalence()


if __name__ == "__main__":
    main()
