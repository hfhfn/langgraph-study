from pathlib import Path

from langgraph.graph.state import CompiledStateGraph


def output_pic_graph(app: CompiledStateGraph, filename: str = "graph.jpg"):
    try:
        png_data = app.get_graph().draw_mermaid_png()
        # 以本文件所在目录为基准，保证从任意工作目录运行都能保存成功
        output_dir = Path(__file__).resolve().parent / "graph_img"
        output_dir.mkdir(parents=True, exist_ok=True)
        filepath = output_dir / filename
        filepath.write_bytes(png_data)
        print(f"图已保存: {filepath}")
    except Exception as e:
        print(e)