"""Phase 1 / Step 1 — Experiments that cement the mental model.

Run:  python 01_basics/02_mental_model_experiments.py
Each experiment prints what happened and WHY.
"""

from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    a: int
    b: int
    total: int


def set_b(state: State) -> dict:
    return {"b": state["a"] * 10}  # partial update: only 'b'


def add(state: State) -> dict:
    return {"total": state["a"] + state["b"]}


builder = StateGraph(State)
builder.add_node("set_b", set_b)
builder.add_node("add", add)
builder.add_edge(START, "set_b")
builder.add_edge("set_b", "add")
builder.add_edge("add", END)
graph = builder.compile()


print("=== Exp 1: partial updates are MERGED into state ===")
print(graph.invoke({"a": 2}))  # {'a': 2, 'b': 20, 'total': 22}
print("-> set_b returned only {'b': ...} yet 'a' survived: LangGraph merges.\n")

print("=== Exp 2: the compiled graph is reusable & stateless between runs ===")
print(graph.invoke({"a": 1}))
print(graph.invoke({"a": 5}))
print("-> each invoke() starts from the input you pass; no leakage.\n")

print("=== Exp 3: a node that returns None changes nothing ===")


def noop(state: State) -> None:
    print("   (noop ran, returned nothing)")


b3 = StateGraph(State)
b3.add_node("noop", noop)
b3.add_edge(START, "noop")
b3.add_edge("noop", END)
print(b3.compile().invoke({"a": 1, "b": 2, "total": 3}))
print()

print("=== Exp 4: compile() catches wiring mistakes ===")
bad = StateGraph(State)
bad.add_node("lonely", noop)
# no edge from START -> compile validation fails
try:
    bad.compile()
except Exception as e:  # noqa: BLE001
    print(f"-> {type(e).__name__}: {e}\n")

print("=== Exp 5: keys NOT in the schema are silently dropped (typo trap!) ===")


def bad_node(state: State) -> dict:
    return {"totl": 1}  # typo of 'total'


b5 = StateGraph(State)
b5.add_node("bad_node", bad_node)
b5.add_edge(START, "bad_node")
b5.add_edge("bad_node", END)
print(b5.compile().invoke({"a": 1}))
print("-> no error, no 'totl' in output. A typo = silent bug. Be careful.\n")

print("=== Exp 6: two nodes writing the same key in one step -> error ===")
b6 = StateGraph(State)
b6.add_node("x", lambda s: {"a": s["a"] + 1})
b6.add_node("y", lambda s: {"a": s["a"] + 2})
b6.add_edge(START, "x")  # x and y both start from START => run in parallel
b6.add_edge(START, "y")
try:
    b6.compile().invoke({"a": 1})
except Exception as e:  # noqa: BLE001
    print(f"-> {type(e).__name__}: {str(e).splitlines()[0]}")
print("-> default behaviour is OVERWRITE; parallel writers need a reducer (Step 2).\n")

print("=== Exp 7: stream_mode='values' shows full state after each step ===")
for snap in graph.stream({"a": 3}, stream_mode="values"):
    print("  ", snap)
