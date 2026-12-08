# CS311 Individual Final Project — Phase 2 (`pyformlang` Implementation)

- **Student:** Ahmed Mohamed Ali Hafez (ID: `24030109`, GitHub: [`Ahmed-Hafez22`](https://github.com/Ahmed-Hafez22))
- **Course:** CS311 — Introduction to Theoretical Computer Science, Innovation University
- **Instructor:** Dr. Ahmed Abdelhafeez
- **Release Tag:** `v1.0`

---

## 1. Original Research Paper Reference & DOI

> **Julien Romero.** 2021. *Pyformlang: An Educational Library for Formal Language Manipulation.* In *Proceedings of the 52nd ACM Technical Symposium on Computer Science Education (SIGCSE '21)*, March 13–20, 2021, Virtual Event, USA. ACM, New York, NY, USA, 576–582.  
> **DOI:** [https://doi.org/10.1145/3408877.3432464](https://doi.org/10.1145/3408877.3432464)

---

## 2. Project Overview & Theoretical Mapping to CS311

This repository builds upon the official `pyformlang` library (`pyformlang.finite_automaton` and `pyformlang.regular_expression`) to construct finite automata and implement two fundamental CS311 decidability algorithms explicitly step by step, cross-validating every result against `pyformlang`'s built-in methods.

| Component | Formal CS311 Concept | Implementation |
| --- | --- | --- |
| **Automata Models & Pipeline** | Formal 5-tuple $M = (Q, \Sigma, \delta, q_0, F)$, $\varepsilon$-NFA, Subset Construction, and Hopcroft minimization via `Regex` $\to$ `to_epsilon_nfa()` $\to$ `to_deterministic()` $\to$ `minimize()` | [`src/automata_models.py`](src/automata_models.py) |
| **Core Algorithm (1): DFA Emptiness Decision ($E_{\text{DFA}}$)** | $E_{\text{DFA}} = \{\langle D \rangle : L(D) = \emptyset\}$. 4-step BFS reachability (`collections.deque`) over `dfa.start_states`, `dfa.final_states`, `dfa.symbols`, and `dfa.to_dict()`. Returns `(True, None)` if `visited & dfa.final_states == ∅`, or `(False, shortest_witness_word)` via parent pointers. Cross-checked with `dfa.is_empty()`. | [`decide_dfa_emptiness`](src/core_algorithms.py) |
| **Core Algorithm (2): DFA Equivalence Decision ($EQ_{\text{DFA}}$)** | $EQ_{\text{DFA}} = \{\langle D_1, D_2 \rangle : L(D_1) = L(D_2)\}$. Constructs the Product Automaton $D_1 \times D_2$ as a `DeterministicFiniteAutomaton` with `State((p, q))` over $\Sigma_1 \cup \Sigma_2$, explicit sink handling for partial DFAs, and XOR final condition $(p \in F_1) \oplus (q \in F_2)$ representing $(L_1 \setminus L_2) \cup (L_2 \setminus L_1)$. Reduces to `decide_dfa_emptiness(product_dfa)` and cross-checks with `is_equivalent_to()`. | [`decide_dfa_equivalence`](src/core_algorithms.py) |

### Key Implementation Highlights
1. **Partial DFA & Mismatched Alphabet Normalization:** Missing transitions in partial DFAs (or differing alphabets $\Sigma_1 \neq \Sigma_2$) are routed to an explicit non-accepting sink sentinel during product construction so `decide_dfa_equivalence` remains sound on both partial and total DFAs.
2. **Shortest Witness / Counterexample Recovery:** Because `decide_dfa_emptiness` explores `dfa.to_dict()` via BFS over sorted `dfa.symbols`, any returned witness word or distinguishing counterexample is guaranteed to be of minimum length (including `[]` for $\varepsilon$ when $q_0 \in F$).
3. **Cross-Validation with `pyformlang`:** Both core algorithms cross-check their decisions against `dfa.is_empty()` and `is_equivalent_to()` (while explicitly handling `pyformlang`'s internal minimization quirk when comparing two empty DFAs with differing dead-transition structures).

---

## 3. Repository Structure

```text
.
├── src/
│   ├── __init__.py            # Package exports
│   ├── automata_models.py     # Pyformlang DFA, NFA, EpsilonNFA, and Regex pipeline constructors
│   └── core_algorithms.py     # Core Algorithm (1) E_DFA & Core Algorithm (2) EQ_DFA
├── tests/
│   └── test_automata.py       # 9 pytest unit tests covering pipelines, witnesses, & edge cases
├── main.py                    # Interactive CLI demo running all worked CS311 examples
├── sample_outputs.txt         # Captured terminal output from main.py and pytest
├── requirements.txt           # External dependencies (pyformlang, pytest)
└── README.md                  # Documentation, citation, run guide, and paper differences
```

---

## 4. Setup & How to Run

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Run the Interactive CLI Demo
```bash
python main.py
```

### Run the Pytest Suite
```bash
python -m pytest -v
```

---

## 5. Sample Inputs & Outputs

The full captured execution of `python main.py` and `python -m pytest -v` is saved in [`sample_outputs.txt`](sample_outputs.txt). Highlights include:

- **Regex Pipeline (`Regex("(0|1)* 0 1")`):** `EpsilonNFA |Q|=12 -> DFA |Q|=4 -> Minimized DFA |Q|=3`; equivalent to the hand-crafted 3-state `ends in 01` DFA (`decide_dfa_equivalence -> (True, None)`).
- **Core Algorithm (1) (`E_DFA`):**
  - Even number of `1`s $\to$ `empty=False, witness=ε (empty)` (`pyformlang.is_empty()=False`).
  - Ends in `01` $\to$ `empty=False, witness=01` (`pyformlang.is_empty()=False`).
  - Unreachable final state DFA $\to$ `empty=True, witness=None` (`pyformlang.is_empty()=True`).
- **Core Algorithm (2) (`EQ_DFA`):**
  - Minimal 2-state `even 1s` vs. Unminimized 4-state `even 1s` $\to$ `equivalent=True, counterexample=None` (`is_equivalent_to=True`).
  - Partial DFA `{'01'}` vs. `ends in 01` $\to$ `equivalent=False, counterexample=001` (`d1.accepts(['0','0','1'])=False`, `d2.accepts(['0','0','1'])=True`).
  - `ends in 01` vs. `contains 101` $\to$ `equivalent=False, counterexample=01`.

---

## 6. Simplifications & Differences from the Original Paper

1. **Focused Scope on Finite Automata & Regular-Language Decidability:**  
   Julien Romero's *Pyformlang* covers six modules: regular expressions, finite-state automata, finite-state transducers (`FST`), context-free grammars (`CFG`), push-down automata (`PDA`), and indexed grammars (`IndexedGrammar`). Consistent with CS311's automata and decidability focus, this project builds on `pyformlang.finite_automaton` and `pyformlang.regular_expression`, omitting `FST`, `CFG`, `PDA`, and `IndexedGrammar`.
2. **Explicit Pedagogical Algorithms Alongside Library Primitives:**  
   Rather than relying solely on `pyformlang`'s opaque built-in `is_empty()` and Hopcroft-minimization `is_equivalent_to()`, we explicitly implement the textbook 4-step BFS reachability algorithm ($E_{\text{DFA}}$) and Product Construction with XOR symmetric difference ($EQ_{\text{DFA}}$) over `pyformlang` objects. Unlike `pyformlang.is_equivalent_to()` (which returns only a `bool`), our `decide_dfa_equivalence` also produces a **shortest concrete counterexample word** whenever $L(D_1) \neq L(D_2)$ and handles partial/mismatched-alphabet DFAs uniformly.
3. **Console Output Instead of Graphviz/NetworkX Rendering:**  
   While `pyformlang` supports `.dot` export and NetworkX `MultiDiGraph` visualization, our CLI (`main.py`) formats formal 5-tuples, product state counts, and witness traces directly in the terminal for lightweight, cross-platform execution.
