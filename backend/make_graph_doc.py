from graph import build
m = build().get_graph().draw_mermaid()
open("../docs/graph.md", "w", encoding="utf-8").write("# LangGraph workflow\n\n```mermaid\n" + m + "\n```\n")
print("ok")
