"""Phase 1 / Step 1 — Mental model: State, Nodes, Edges, StateGraph, compile(), invoke().

No LLM. Two nodes run in sequence:

    START -> greet -> shout -> END

Run:  python 01_basics/01_hello_graph.py
"""

from typing import TypedDict

from langgraph.graph import END, START, StateGraph


# 1) STATE — the shared data every node reads from / writes to.
class State(TypedDict):
    name: str
    greeting: str
    shouted: str


# 2) NODES — plain functions: take state, return a PARTIAL update (a dict).
def greet(state: State) -> dict:
    print(f"[greet] got name={state['name']!r}")
    return {"greeting": f"Hello, {state['name']}!"}


def shout(state: State) -> dict:
    print(f"[shout] got greeting={state['greeting']!r}")
    return {"shouted": state["greeting"].upper()}


# 3) GRAPH — register nodes, then wire edges.
builder = StateGraph(State)
builder.add_node("greet", greet)
builder.add_node("shout", shout)

builder.add_edge(START, "greet")  # entry point
builder.add_edge("greet", "shout")
builder.add_edge("shout", END)  # finish

# 4) COMPILE — validates the graph and returns a runnable.
graph = builder.compile()

if __name__ == "__main__":
    # 5) INVOKE — run it with the initial state; returns the FINAL state.
    result = graph.invoke({"name": "Mohit"})
    print("\nFinal state:", result)

    # Bonus: see what each step changed (one event per node).
    print("\n--- stream_mode='updates' ---")
    for event in graph.stream({"name": "Ada"}, stream_mode="updates"):
        print(event)

    # Bonus: Mermaid text of the graph (paste into https://mermaid.live).
    print("\n--- graph (mermaid) ---")
    print(graph.get_graph().draw_mermaid())
