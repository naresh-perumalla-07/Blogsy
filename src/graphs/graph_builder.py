from langgraph.graph import END, START, StateGraph

from src.nodes.blog_node import BlogNode
from src.states.blogstate import BlogState


class GraphBuilder:
    def __init__(self, llm) -> None:
        self.llm = llm

    def setup_graph(self):
        graph = StateGraph(BlogState)
        blog_node = BlogNode(self.llm)

        graph.add_node("title_creation", blog_node.title_creation)
        graph.add_node("content_generation", blog_node.content_generation)
        graph.add_node("translation", blog_node.translation)

        graph.add_edge(START, "title_creation")
        graph.add_edge("title_creation", "content_generation")
        graph.add_conditional_edges(
            "content_generation",
            blog_node.route_decision,
            {
                "translate": "translation",
                "default": END,
            },
        )
        graph.add_edge("translation", END)
        return graph.compile()

