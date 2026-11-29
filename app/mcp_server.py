"""第6回: 用語集と各回の要点を MCP サーバーとして公開する。

使い方:
    uv run python -m app.mcp_agent --list-tools     # このサーバーが公開するツールを一覧する（APIキー不要）
    uv run python -m app.mcp_server --http          # Streamable HTTP で起動する（http://127.0.0.1:8000/mcp）

引数なしで実行すると stdio（標準入出力）で待ち受ける。これは MCP クライアント（app.mcp_agent など）が
サブプロセスとして起動する使い方なので、手で実行すると入力待ちのまま止まって見える。

第3回では tools.py の関数を agent.py に直接登録した。MCP サーバーにすると、同じ関数を
エージェントのプログラム（app/mcp_agent.py）からも、MCP に対応したほかのソフトウェアからも、
共通の手順で使えるようになる。
"""

# MCPクライアントがJSON設定に基づき、このサーバーを別プロセスとして起動する。

import argparse

from mcp.server.mcpserver import MCPServer

from app import tools

# 用語集のMCPサーバーを、プログラムの中で用意する部分
# サーバーの名前と説明。クライアントに表示される（設定ファイル側のキー "glossary" とは別物）
server = MCPServer(
    "aie2026-glossary",
    instructions="AIE2026（AIエンジニアリング実践講座）の用語集と各回の要点を提供する。",
)

# 先ほど用意した server に、公開するツールを3つ登録する処理
# 第3回と同じ関数を、そのまま MCP のツールとして公開する。docstring と型ヒントが説明文になる
# tools.py にある search_glossary 関数を、「このMCPサーバーで使えるツール」として登録
server.tool()(tools.search_glossary)

# 宿題・基礎: get_lecture_summary も公開する
# 同じように、講義の要点を返す get_lecture_summary 関数も登録
server.tool()(tools.get_lecture_summary)
# make_quiz をMCPのツールとして公開
server.tool()(tools.make_quiz)


# コマンドの指定を読み取り、通信方法を選んでMCPサーバーを起動する部分
def main() -> None:
    parser = argparse.ArgumentParser(description="用語集 MCP サーバー")
    parser.add_argument(
        "--http", action="store_true", help="Streamable HTTP で起動する（既定は stdio）"
    )
    args = parser.parse_args()
    if args.http:
        print("MCP サーバーを http://127.0.0.1:8000/mcp で起動します（Ctrl+C で停止）")
        server.run(transport="streamable-http")
    else:
        # stdio では標準出力がプロトコルの通信路になるので、print してはいけない
        server.run()


if __name__ == "__main__":
    main()
