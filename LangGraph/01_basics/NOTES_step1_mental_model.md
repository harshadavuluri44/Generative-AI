# Phase 1 · Step 1 — The LangGraph Mental Model

**Topic:** State, Nodes, Edges, `StateGraph`, `compile()`, `invoke()`
**Build:** Hello-world graph with 2 nodes, no LLM → `01_hello_graph.py`
**Experiments:** `02_mental_model_experiments.py`

Run from the `LangGraph/` folder with the venv active:

```bash
source .venv/bin/activate
python 01_basics/01_hello_graph.py
python 01_basics/02_mental_model_experiments.py
```

---

## 1. Why LangGraph exists

A plain LLM call is `input -> LLM -> output`. Real agents need more:

- **Loops**: call the LLM, run a tool, look at the result, call the LLM again...
- **Branches**: "if the answer is unsure, search; else respond."
- **Memory**: remember what happened earlier.
- **Pauses**: wait for a human to approve something.
- **Recovery**: resume after a crash.

A *chain* (A -> B -> C) is a straight line; it cannot loop or branch cleanly.
LangGraph models your program as a **graph**, so cycles and branches are
first-class. It is a low-level **orchestration framework**: it does not hide
prompts or force an architecture. It only controls *what runs, in what order,
with what shared data*.

> This is the answer to the Phase 1 checkpoint question:
> "Why graphs instead of chains?" → because agents need **loops, branching,
> shared state, and persistence**, and a graph expresses all of these naturally.

---

## 2. The four building blocks

```
        ┌──────────────────── STATE (shared notebook) ────────────────────┐
        │  {"name": "Mohit", "greeting": "...", "shouted": "..."}         │
        └───────▲──────────────────▲──────────────────▲───────────────────┘
                │ read / write     │                  │
 START ───────► greet ───────────► shout ───────────► END
   edge       node      edge      node       edge
```

| Concept | What it is | In code |
|---|---|---|
| **State** | The shared data that flows through the graph. A schema (keys + types) plus the current values. | `class State(TypedDict)` |
| **Node** | A unit of work. A normal Python function: `state -> partial update`. | `def greet(state): ...` |
| **Edge** | A connection saying "after node X, run node Y". | `add_edge("greet", "shout")` |
| **Graph** | The nodes + edges + state schema, assembled. | `StateGraph(State)` |

Plus two special pseudo-nodes:

- `START` — virtual entry point. `add_edge(START, "first_node")` says where to begin.
- `END` — virtual exit point. Reaching it stops the run.

One-line summary (from the LangGraph docs): **nodes do the work, edges tell
what to do next.**

### 2.1 State

State is the single source of truth for a run. Every node receives the
*current* state and can write back to it.

```python
from typing import TypedDict

class State(TypedDict):
    name: str
    greeting: str
    shouted: str
```

Notes:
- Defined with `TypedDict` (lightest), a `dataclass`, or a Pydantic `BaseModel`
  (adds runtime validation). Step 2 covers these in depth.
- Keys are the **channels** of the graph. Each key is an independent slot.
- You do **not** need to supply every key at the start. `invoke({"name": "x"})`
  is fine; missing keys are simply absent until some node writes them.

### 2.2 Nodes

A node is just a function (sync or `async`). Signature:

```python
def greet(state: State) -> dict:
    return {"greeting": f"Hello, {state['name']}!"}
```

Rules to internalize:

1. **Input** = the full current state.
2. **Output** = a *partial update* (a dict with only the keys you changed).
   LangGraph merges it into the state. You never return the whole state
   (though you may).
3. A node should **not mutate** the incoming state in place. Return updates.
4. Returning `None` / `{}` = "no change" (Experiment 3).
5. Nodes can do *anything*: call an LLM, hit an API, query a DB, or plain math.
   LangGraph does not care.

Register with a name:

```python
builder.add_node("greet", greet)   # (name, function)
# builder.add_node(greet)          # shorthand: name defaults to function name
```

### 2.3 Edges

Edges define control flow.

| Edge type | API | Meaning |
|---|---|---|
| Normal | `add_edge("a", "b")` | After `a`, always go to `b` |
| Entry | `add_edge(START, "a")` | Begin at `a` |
| Exit | `add_edge("z", END)` | After `z`, finish |
| Conditional | `add_conditional_edges(...)` | A function decides the next node — **Step 3** |

If one node has two outgoing normal edges (or two nodes both start from
`START`), the targets run **in parallel** in the same step (Experiment 6).

### 2.4 `StateGraph` (the builder)

```python
builder = StateGraph(State)
```

- It is a **builder**, not something you run. You add nodes and edges to it.
- You pass it the **state schema** so it knows the channels.
- Think of it as a blueprint drawn on paper.

### 2.5 `compile()`

```python
graph = builder.compile()
```

- Turns the blueprint into an **executable** (a `CompiledStateGraph`, which is
  a LangChain `Runnable`).
- **Validates structure**: e.g. no entry point → `ValueError` (Experiment 4);
  edges to unknown nodes → error; unreachable setup problems.
- Later you pass options here: `checkpointer=` (memory, Phase 3),
  `interrupt_before=` (human-in-the-loop), etc.
- You **must** compile before running. The builder itself can't `invoke`.

### 2.6 `invoke()`

```python
result = graph.invoke({"name": "Mohit"})
```

- Runs the graph to completion with the given **initial state**.
- Returns the **final state** (a dict with all keys).
- Because the compiled graph is a `Runnable`, it also has `stream()`,
  `ainvoke()`, `astream()`, `batch()`. (Streaming gets its own step.)

---

## 3. How execution really works (the "super-step" model)

LangGraph's runtime is inspired by Google's **Pregel** (message passing) model.
You don't need the theory, only this:

1. Input is written to state.
2. `START` triggers the first node(s).
3. The graph proceeds in discrete **super-steps**:
   - Run all nodes that are *ready* in this step (in parallel if several).
   - Collect their returned updates.
   - Apply the updates to state (using each key's **reducer**).
   - Work out which nodes the edges activate for the *next* step.
4. Repeat until `END` is reached (or nothing is left to run).
5. The final state is returned.

For our hello graph:

| Super-step | Runs | State after |
|---|---|---|
| 0 | (input) | `{name: "Mohit"}` |
| 1 | `greet` | `{name, greeting: "Hello, Mohit!"}` |
| 2 | `shout` | `{name, greeting, shouted: "HELLO, MOHIT!"}` |

Why this matters later:
- A **checkpoint** (persistence) is saved at the end of each super-step → this
  is what enables memory, resume-after-crash, human-in-the-loop, time travel.
- A **recursion limit** (default 25 super-steps) protects against infinite
  loops in cyclic graphs.

---

## 4. Reducers: the one concept to preview

When a node returns `{"key": value}`, *how* is that combined with the existing
value? That rule is the key's **reducer**.

- **Default reducer = overwrite** (last write wins). That is what our hello
  graph uses.
- If two nodes write the same key in the *same* super-step with the default
  reducer → `InvalidUpdateError` (Experiment 6), because there's no way to know
  which should win.
- Custom reducers (`Annotated[list, add]`, `add_messages`) let values
  **accumulate** — this is **Step 2**. Just remember: *no reducer = overwrite*.

---

## 5. Walkthrough of `01_hello_graph.py`

```python
class State(TypedDict):            # 1. define the shared data shape
    name: str
    greeting: str
    shouted: str

def greet(state): return {"greeting": f"Hello, {state['name']}!"}     # 2. nodes
def shout(state): return {"shouted": state["greeting"].upper()}

builder = StateGraph(State)        # 3. blueprint
builder.add_node("greet", greet)
builder.add_node("shout", shout)
builder.add_edge(START, "greet")   #    wiring: START -> greet -> shout -> END
builder.add_edge("greet", "shout")
builder.add_edge("shout", END)

graph = builder.compile()          # 4. validate + make runnable
graph.invoke({"name": "Mohit"})    # 5. run
```

Actual output:

```
[greet] got name='Mohit'
[shout] got greeting='Hello, Mohit!'
Final state: {'name': 'Mohit', 'greeting': 'Hello, Mohit!', 'shouted': 'HELLO, MOHIT!'}
```

Notice `name` is still in the final state even though neither node returned it:
updates are **merged**, not replaced.

`stream_mode="updates"` shows what each node contributed:

```
{'greet': {'greeting': 'Hello, Ada!'}}
{'shout': {'shouted': 'HELLO, ADA!'}}
```

`stream_mode="values"` shows the full state after each step:

```
{'a': 3}
{'a': 3, 'b': 30}
{'a': 3, 'b': 30, 'total': 33}
```

Visualizing: `graph.get_graph().draw_mermaid()` prints Mermaid text; paste into
<https://mermaid.live>. (`draw_ascii()` needs `pip install grandalf`.)

```mermaid
graph TD;
    __start__ --> greet;
    greet --> shout;
    shout --> __end__;
```

---

## 6. What the experiments teach (`02_mental_model_experiments.py`)

| # | Experiment | Lesson |
|---|---|---|
| 1 | Node returns only `{"b": ...}` | Updates are **merged**; other keys survive |
| 2 | `invoke` twice with different input | A compiled graph is **reusable**; each run starts from your input |
| 3 | Node returns `None` | **No change** to state |
| 4 | No edge from `START` | `compile()` raises `ValueError` — structure is validated |
| 5 | Return key `"totl"` (typo) | **Silently dropped** — no error. A typo is a silent bug! |
| 6 | Two parallel nodes write the same key | `InvalidUpdateError`; default = overwrite, so you need a **reducer** (Step 2) |
| 7 | `stream_mode="values"` | See full state after every super-step |

> Exp 5 behaviour (silently ignoring unknown keys) was observed on
> langgraph 1.2.x in this venv. Behaviour can vary between versions; the safe
> habit is: **double-check key names**, or use Pydantic state for validation.

---

## 7. Common mistakes / gotchas

1. **Forgetting `compile()`** → `StateGraph` has no `invoke`.
2. **Forgetting `START` edge** → `ValueError: Graph must have an entrypoint`.
3. **Forgetting an edge to `END`** on the last node. Not always an error, but
   be explicit; a dangling node is a classic source of confusion.
4. **Returning the wrong key** → silently ignored (see Exp 5).
5. **Mutating state in place** (`state["x"].append(..)`) instead of returning an
   update. It can work by accident but breaks reducers/checkpointing.
6. **Expecting memory between `invoke` calls.** There is none without a
   checkpointer (Phase 3). Each `invoke` is a fresh run.
7. **Node names must be unique strings**, and `__start__` / `__end__` are
   reserved.
8. **Parallel writes to one key** without a reducer → `InvalidUpdateError`.

---

## 8. Mental-model cheat sheet

```
Define State  ->  write Node functions  ->  StateGraph(State)
   ->  add_node / add_edge (START ... END)  ->  compile()  ->  invoke(input)
```

- State = shared notebook; nodes read it and write partial updates.
- Edges = who runs next. `START`/`END` = begin/finish.
- `StateGraph` = blueprint, `compile()` = validated machine, `invoke()` = run.
- Execution = super-steps; updates applied via reducers (default overwrite).
- Graph (not chain) because agents need loops, branches, memory, pauses.

---

## 9. Self-check questions

Answer these without looking; if shaky, re-read the section noted.

1. What is the difference between `StateGraph` and the object `compile()` returns? (§2.4, 2.5)
2. What must a node return? What happens if it returns `None`? (§2.2)
3. Why did `name` survive in the final state even though no node returned it? (§5)
4. What do `START` and `END` represent — are they real nodes? (§2)
5. What is a super-step, and why will it matter for persistence? (§3)
6. Why did Exp 6 raise an error, and how will Step 2 fix it? (§4)
7. Why are agents modeled as graphs rather than chains? (§1)

## 10. Practice exercises (do these yourself)

1. Add a third node `exclaim` between `shout` and `END` that appends `"!!!"` to `shouted`.
2. Add a node that computes `len(name)` into a new state key `name_length`
   (remember to add the key to `State`).
3. Make `greet` and a new node `count` both start from `START` (parallel), each
   writing a *different* key, then join into `shout`. Does it work? Why?
4. Intentionally typo a returned key and confirm it is dropped.
5. Print `graph.get_graph().draw_mermaid()` and paste it into mermaid.live.

---

## 11. References

- LangGraph docs: <https://langchain-ai.github.io/langgraph/>
- Low-level concepts (Graphs, State, Nodes, Edges): the "Graph API overview" in the docs
- Next: **Step 2 — State & reducers** (`TypedDict`/Pydantic, `Annotated[list, add_messages]`)
