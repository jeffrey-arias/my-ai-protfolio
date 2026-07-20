from langgraph.graph import END, StateGraph

from graph.edges import route_after_grade
from graph.nodes import grade_node, retrieve_node
from graph.state import GraphState


def build_graph():
    """
    retrieve -> grade -> (grade found nothing? retrieve again, once, with a
    wider k : end). The compiled graph's final state's "graded" field holds
    the chunks the chat router should ground its answer in.
    """
    graph = StateGraph(GraphState)
    graph.add_node("retrieve", retrieve_node)
    graph.add_node("grade", grade_node)

    graph.set_entry_point("retrieve")
    graph.add_edge("retrieve", "grade")
    graph.add_conditional_edges("grade", route_after_grade, {"retrieve": "retrieve", "end": END})

    return graph.compile()
