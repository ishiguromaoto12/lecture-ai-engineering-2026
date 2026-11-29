# 第6回 解答

## 演習

<!-- [tool call] の行は、表示された行をそのまま貼り付けてください。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 1 のツールの名前：`glossary_search_glossary`
- STEP 2 の [tool call]：

```text
[tool call]   glossary_search_glossary({'query': '3レベル'})
```

- STEP 3 の [tool call]：

```text
[tool call]   fetch_fetch({'url': 'https://modelcontextprotocol.io/'})
```

- STEP 4 の [tool call]：

```text
[tool call]   aws_aws___search_documentation({'search_phrase': 'Amazon S3 バージョニング', 'topics': ['general']})
[tool call]   aws_aws___search_documentation({'search_phrase': 'Using versioning in S3 buckets', 'topics': ['general']})
```

### 実行環境と作業の分担

MacのVS Codeのターミナルで、既存のuvと仮想環境を使った。共有した出力ではPython 3.13.5、Pydantic AI 2.57.0、回答モデルは `gemini-3.5-flash-lite` だった。STEP 1・2はmain上で実行し、その後 `lec06` ブランチを作って設定ファイルの編集と以降の確認を行った。

設定ファイルとサーバーの編集、コマンドの実行は自分で行った。Codexには手順とコードの説明、共有した結果の読み取り、解答の記録・整理を依頼した。この解答は共有した出力をもとにした記録であり、記録のためにAPIを再実行していない。

### ツール一覧で確認したこと

`uv run python -m app.agent --list-tools` では、`search_glossary`、`get_lecture_summary`、`search_materials`、`make_quiz`、`save_learning_log` の5個が表示された。MCP版の初期設定では `glossary_search_glossary` の1個だけだった。関数が `tools.py` にあるだけではMCP経由で使えるようにはならず、サーバー側で公開する必要がある。

`app/mcp_servers.json` に接続先を追加し、段階ごとに `uv run python -m app.mcp_agent --list-tools` を実行した。

| 確認時点 | 用語集 | fetch | AWS Knowledge | 合計 |
|---|---:|---:|---:|---:|
| 初期設定 | 1 | 0 | 0 | 1 |
| fetch追加後 | 1 | 1 | 0 | 2 |
| AWS追加後 | 1 | 1 | 5 | 7 |

用語集は `uv run python -m app.mcp_server`、fetchは `uvx mcp-server-fetch==2026.11.11 --no-readability-js` でMac内に起動した。fetch追加後の初回の一覧取得では `Installed 46 packages in 64ms` と表示された。AWS Knowledgeは `https://knowledge-mcp.global.api.aws` にURLで接続した。

AWSから受け取ったツールは、`aws_aws___read_documentation`、`aws_aws___search_documentation`、`aws_aws___list_regions`、`aws_aws___get_regional_availability`、`aws_aws___retrieve_skill` の5個だった。ここでの個数は今回接続した時点の値である。各ツールの名前・説明文・引数を受け取れたことを確認し、すべてを実行したわけではない。`--list-tools` はテスト用モデルを使うため、Gemini APIを呼ばない。

### 質問と回答・実行結果

実行したコマンドは次のとおり。共有ログの質問中の空白も含めて記録した。

```bash
uv run python -m app.mcp_agent --trace "AIE2026の講座の 宿題にある「3レベル」とは何ですか？"
uv run python -m app.mcp_agent --trace "https://modelcontextprotocol.io/ の冒頭を日本語で3行に要約して"
uv run python -m app.mcp_agent --trace "AWSのドキュ メントを検索して、Amazon S3 のバージョニングを2行で説明して"
```

| STEP | 回答・取得の結果 | ツール呼び出し回数 | モデル応答回数 | 入力／出力トークン |
|---|---|---:|---:|---:|
| 2 | 用語集から「宿題の3レベル」が返り、基礎・実装・発展と、どれか1つで完了することを回答した | 1 | 2 | 715／127 |
| 3 | 指定URLをfetchで取得し、MCPについて日本語3行の要約が返った | 1 | 2 | 2,230／111 |
| 4 | 日本語と英語の検索語で計2回検索し、S3のバージョニングについて2行の回答が返った | 2 | 3 | 11,115／124 |

STEP 3では `robots.txt` の取得、トップページの307リダイレクト、移動先の `docs/2026-07-28/getting-started/intro.md` の200応答が表示された。STEP 4では、1回目の返り値の冒頭に `InternalError` や `SlowDown` に関するタイトルがあり、その後AIが英語の検索語で再検索していた。2回目の冒頭には `What is Amazon S3?` と `S3 Versioning` の本文が見えた。再検索の理由をモデルの内部判断として確認したわけではない。

traceの `[tool return]` は途中で省略されているため、取得した全結果や引用元との対応を完全に照合した記録ではない。時間・費用は今回共有した出力に表示されておらず、記録していない。

### 気づき・疑問

コードとCodexの説明を確認し、接続準備とAIの判断を区別した。JSONの読み込み、サーバーの起動・接続、ツール一覧の取得はPythonとライブラリが行う。LLMは受け取ったツールの説明から、使うツールと引数を選び、返ってきた結果を読んで回答する。MCPサーバーの一覧取得は `tools/list`、ツールの実行要求は `tools/call` で行われる。

`tools.py` の用語集検索はPythonによる文字列検索であり、それ自体がLLMを呼ぶわけではない。ツール呼び出し回数とモデル応答回数も別で、STEP 4では検索2回に対してモデル応答は3回だった。

外部ツールを追加する前に把握することとして、提供元・ソースコードと、アクセス範囲・情報の送信先を課題文とCodexの説明で確認した。fetchはMac内でプログラムを実行し、AWS Knowledgeには検索内容が送られる。また、取得結果はエージェントからGeminiにも渡る。`localhost` はfetchが動くコンピュータ自身を指し、非公開アドレスへのアクセスを許可すると、ローカルのWeb画面などの内容が外部のAIへ渡る可能性があると整理した。非公開アドレスへの取得や制限解除は実験しておらず、README原文を別途調査した記録でもない。

## 宿題

<!-- 基礎・実装・発展のどれか1つに取り組めば完了です。 -->

- 取り組んだレベル：基礎・実装・発展
- やったこと：用語集MCPサーバーに、既存の `get_lecture_summary` と `make_quiz` を公開した。実装では、存在しない回を指定した際の返り値とAIの回答を確認した。発展ではCodexのMCP設定を公式資料で調べ、演習のJSONと比較した。Claude Codeの設定も補足で比較した。
- 結果：追加した2つのツールが、それぞれ質問への回答でMCP経由で呼ばれた。Codexについて設定場所・起動方法・URL接続・有効範囲を整理できた。基礎時点の全体テストは72件成功・既存の準備エラー5件だった。実装後のPR準備では、CodexがAPIを使わない関連テスト13件と、MCP直接呼び出し3件の成功を確認した。その後、既存エラーは別PRで修正し、一時コピーでの統合確認を経て、修正を実際に取り込んだlec06でも全体79件の成功を確認した。
- 気づき・疑問：エージェント側を変更せずにツールを増やせた。Pythonの処理とLLMの回答生成は別であり、処理できないことも通常の返り値で伝えられる。接続設定はクライアントごとに違うが、同じMCPサーバーを接続先として利用する構成にできる。

### 基礎：講義の要点を返すツールの公開

#### やったこと

自分で `app/mcp_server.py` に次の登録を追加した。コードの役割をCodexに質問し、説明用のコメントも追記した。

```python
server.tool()(tools.get_lecture_summary)
```

`get_lecture_summary` の処理は既に `tools.py` にあり、今回はMCPでの公開を追加した。`app/mcp_agent.py` と `tools.py` は変更していない。接続先のJSONは演習でfetch・AWSを追加したものを引き続き使い、基礎のために新たな接続設定は追加していない。基礎の確認時点では演習の変更をまだコミットしておらず、作業ツリーにはJSONとサーバー両方の変更が残っていた。

#### 一覧取得と質問で確認した結果

`uv run python -m app.mcp_agent --list-tools` を実行すると、合計7個から8個に増え、次のツールが表示された。

```text
[glossary_get_lecture_summary]
  指定した回（1始まりの整数）の講義の要点を返す。

  「第3回では何を学ぶ？」のように、回の内容や関係を聞かれたときに使う。
  引数: {"lecture": {"title": "Lecture", "type": "integer"}}
```

その後、自分で次の質問を実行した。

```bash
uv run python -m app.mcp_agent --trace "第2回では何 を学びますか？"
```

```text
[tool call]   glossary_get_lecture_summary({'lecture': 2})
[tool return] glossary_get_lecture_summary -> # 第2回 ファインチューニングとLoRA
[usage] 入力 5,938 tokens / 出力 258 tokens / モデル応答 2 回
```

上記の返り値は、共有された表示の冒頭だけを抜粋した。実際のtraceでも後半が省略されていた。回答は、事前学習とファインチューニング、SFT、PEFTとLoRA、QLoRA、Colabでの演習を挙げ、最後に「関連回：第2回」と示した。ツール呼び出しは1回、モデル応答は2回だった。

ツールは `data/lectures/02.md` の保存済みの文章を読み出す。ツール自身がAIで要約を生成するのではなく、返った文章をLLMが読んで質問への回答を作る、という役割分担を確認した。

#### テストと残る制約

自分で `uv run pytest -q` を実行し、次の結果になった。

```text
72 passed, 5 errors in 2.40s
```

5件はいずれも `lectures/02/experiments/tests/test_glossary_experiment.py` のテスト準備中に、`ValueError: 用語集にない定義が学習データに含まれています` となった。現在の用語集と、第2回で保存した学習データの定義の不整合による。Codexが講師側の更新を統合する前後にも同じ5件を確認しており、今回の基礎の変更で新しいエラーは増えていない。既存エラーは未修正で、全体テストがすべて成功したとは扱わない。

エージェントは接続先からツールの一覧を取得するため、サーバー側の登録を増やすだけで、新しいツールの説明と引数を受け取って使えることを確認できた。今回の実APIによる動作確認は上記の質問1件である。

### 実装：クイズツールの公開と範囲外の回への応答

#### やったこと

自分で `app/mcp_server.py` に次の登録を追加した。

```python
server.tool()(tools.make_quiz)
```

第3回で作成した `tools.py` の `make_quiz` をそのまま使った。指定した回の用語がないときに、`第{lecture}回の用語は見つかりませんでした。` を `return` する処理が既にあるため、その処理自体は変更していない。エージェント側のコードや接続設定も、実装課題のためには変更していない。

#### 一覧取得と実行結果

自分で `uv run python -m app.mcp_agent --list-tools` を実行し、合計8個から9個に増えたことを確認した。追加されたツールは `glossary_make_quiz` で、指定した回の用語集から問題と答えを1問返す説明と、整数の引数 `lecture` が表示された。

次に、範囲外の回を指定して実行した。モデルは引き続き `gemini-3.5-flash-lite` である。

```bash
uv run python -m app.mcp_agent --trace "第99回のクイズを作って"
```

共有した出力の回答とtraceは次のとおりだった。

```text
第99回という回は設定されていないため、確認問題を作成することができません。

（関係する回：該当なし）

--- trace ---
[tool call]   glossary_make_quiz({'lecture': 99})
[tool return] glossary_make_quiz -> 第99回の用語は見つかりませんでした。…
[usage] 入力 5,618 tokens / 出力 44 tokens / モデル応答 2 回
```

AIが `lecture=99` でツール実行を要求し、Pythonが返したメッセージをMCP経由で受け取り、問題を作れないと説明した。ツール呼び出しは1回、モデル応答は2回だった。実行と編集は自分で行い、Codexには説明と結果の記録を依頼した。

#### 気づきと残る確認

用語が見つからない場合でも、今回の処理は例外で停止するのではなく、通常の返り値としてメッセージを返している。そのため `[tool error]` ではなく `[tool return]` に表示され、モデルがそれを読んで回答できた。今回の回答では、存在しない回のクイズを作り上げず、作成できないことを伝えた。ただし、ツールが直接確認したのは「第99回に対応する用語が用語集にない」ことであり、講座全体の回の設定を別途調べたわけではない。

実APIで確認したのは範囲外の質問1件である。正常な回のクイズをLLM経由で作成する確認、別の範囲外の引数、複数回の実API実行、`raise` に変更した場合との比較はまだ行っていない。全体テストの記録は前述の基礎時点のもので、`make_quiz` 公開後の再実行結果ではない。後述のPR準備で、Codexが正常な回と範囲外の回をローカルMCP経由で直接呼び、LLMを使わずに確認した。APIを使う追加実験は、この記録のためには実行していない。

### 発展：CodexのMCP設定を調べて演習と比較する

#### 対象・調査日・作業の分担

普段使っているCodexを主対象に選び、2026年11月29日に調べた。Codexに公式ドキュメントの調査を依頼し、自分は説明と設定例を確認しながら、ローカルのプログラムとLLMの役割、設定ファイルとサーバーの関係を質問した。比較内容と解答の文章化はCodexが担当した。補足としてClaude Codeについても公式資料を調べた。

CodexがこのMacで `command -v codex`、`codex --version`、`codex mcp --help`、`codex mcp add --help` を実行した。VS CodeのCodex拡張に同梱された実行ファイルが見つかり、バージョンは `codex-cli 0.171.0-alpha.13.2` だった。これはCodexによる読み取り確認で、自分が同じコマンドを実行した記録ではない。

#### 4項目の比較

| 調べた項目 | 演習のエージェント | CodexのローカルCLI・IDE拡張 |
|---|---|---|
| 設定を書く場所 | `app/mcp_servers.json` | ユーザー設定は `~/.codex/config.toml`、プロジェクト設定はリポジトリ内の `.codex/config.toml` |
| コマンドで起動する書き方 | `mcpServers` 内に `command` と `args` を書く | TOMLの `[mcp_servers.名前]` に `command` と `args` を書く。`cwd` で起動時の作業フォルダも指定できる |
| URLで接続する書き方 | `mcpServers` 内に `url` を書く | TOMLの `[mcp_servers.名前]` に `url` を書く |
| 有効範囲 | この演習アプリが指定したJSONを読み込む。Codexなど別のソフトには自動で登録されない | ユーザー設定は複数プロジェクトに共通する設定、プロジェクト設定はそのプロジェクト用。プロジェクト設定の読み込みには信頼済みであることが必要 |

CodexのCLIとIDE拡張は設定を共有する。[OpenAI公式：MCPの接続設定](https://learn.chatgpt.com/docs/extend/mcp?surface=cli#connect-codex-to-an-mcp-server)、[設定項目](https://learn.chatgpt.com/docs/extend/mcp?surface=cli#stdio-servers)を参照した。

#### 今回のサーバーをCodex用に書く場合の例

以下は公式の設定項目を使い、今回の接続先を当てはめて比較したTOMLの説明例である。実際のCodex設定ファイルには保存しておらず、登録・接続を検証した設定ではない。

```toml
[mcp_servers.glossary]
command = "uv"
args = ["run", "python", "-m", "app.mcp_server"]
cwd = "/Users/ishiguromakototo/Desktop/lecture-ai-engineering-2026"

[mcp_servers.aws]
url = "https://knowledge-mcp.global.api.aws"
```

`glossary` は、指定したリポジトリで `uv run python -m app.mcp_server` を起動する設定である。`cwd` はコマンドを実行する場所を指定するもので、設定の有効範囲をプロジェクトに限定する項目ではない。有効範囲は、ユーザー用・プロジェクト用のどの設定に書くかで区別する。`aws` は外部で動いているサーバーに接続する設定なので、起動コマンドを指定しない。[公式：HTTP接続](https://learn.chatgpt.com/docs/extend/mcp?surface=cli#streamable-http-servers)も参照した。

#### クライアント・LLM・サーバーの役割

演習では `mcp_agent.py` とPydantic AIが接続設定を読み、サーバーを起動・接続してツール一覧を取得し、LLMとのやり取りを進める。Codexから今回の用語集サーバーを使う構成では、このクライアント側の役割をCodexが担当する。そのため `mcp_agent.py` を別途起動する必要はなく、同じ `mcp_server.py` と `tools.py` を接続先として利用できる。

CodexをLLMだけの名前として捉えていたが、Macにインストールされるクライアントプログラムと、判断・文章生成を行うLLMを区別した。ローカルのCLI・IDE拡張でOpenAIのクラウドモデルを使う場合、設定の読み込みやローカルツールの実行はMac側、モデルの推論はクラウド側になる。クラウド実行の利用形態もあるため、すべてのCodexが同じ配置になるとは扱わない。[公式：Codex CLI](https://learn.chatgpt.com/docs/codex/cli)、[Codexの実行基盤](https://developers.openai.com/blog/codex-as-a-platform)を参照した。

クライアントは利用可能なツールの情報をLLMに提示し、LLMが選んだ呼び出し要求を、設定されたルールに従ってMCPサーバーへ送る。サーバーは登録したPython関数を実行し、クライアントがその結果をLLMへ戻す。結果を読んで追加のツールが必要か判断したり、回答文を作ったりする部分はLLMが担当する。通信と実行の段取りと、LLMによる判断を区別して整理した。

#### 補足：Claude Codeとの比較

Claude Codeのローカル利用でも、クライアントプログラムが接続とツール実行を担当し、モデルが判断するという役割分担は共通する。実行場所にはローカルとクラウドなどの違いがある。[Anthropic公式：Claude Codeの仕組み](https://code.claude.com/docs/en/how-claude-code-works)を参照した。

MCP設定の形式はJSONで、演習の `mcpServers` と似た形を使う。プロジェクトで共有する設定はルートの `.mcp.json`、ユーザー共通の設定は `~/.claude.json` に保存される。また、自分だけが特定のプロジェクトで使う「local scope」もあり、その設定は `~/.claude.json` 内のプロジェクト別の領域に保存される。CodexのTOMLとは、書式と設定場所・有効範囲の分け方が異なる。[公式：設定範囲](https://code.claude.com/docs/en/mcp#mcp-installation-scopes)を参照した。

`.mcp.json` には、ローカルサーバーなら `command` と `args`、外部のHTTPサーバーなら `"type": "http"` と `url` を書く。AWSの設定例は次のとおりである。これも未適用の比較例である。

```json
{
  "mcpServers": {
    "aws": {
      "type": "http",
      "url": "https://knowledge-mcp.global.api.aws"
    }
  }
}
```

[公式：Claude CodeのMCP設定](https://code.claude.com/docs/en/mcp)では、URLがあるのに `type` を省略した設定はエラーになることも確認した。演習のJSONを、そのままどのクライアントにもコピーできるとは限らない。

設定ファイルは「どう起動・接続するか」を書くもので、「どんなツールがあるか」は接続後にサーバーから取得する。自作の機能を提供する場合は接続設定とサーバーのプログラムを用意するが、今回のAWS Knowledgeやfetchのような既製サーバーなら、自分で `mcp_server.py` を作る必要はなく、URLや既製プログラムの起動方法を設定する。この区別を説明と例で確認した。

#### 実施範囲と残る制約

今回は公式資料と設定例を比較する調査課題として実施した。Codex用の `config.toml` やClaude Code用の `.mcp.json` は作成・変更しておらず、どちらからも今回の自作サーバーを登録して実行する確認はしていない。Codexが `command -v claude` を実行した範囲ではコマンドが見つからなかったが、Mac内にClaude Code関連のソフトが一切ないと確認したわけではない。

設定方法の記録は調査日時点の公式資料に基づくものであり、今後のバージョンや利用形態によって変わる可能性がある。実際に接続する際は、起動フォルダ・実行コマンドの場所・接続状態・公開ツールを改めて確認する。

## PR作成前の確認

2026年11月29日、課題終了後のGit操作をCodexに依頼した。Codexはサーバーの公開ツール数に関するコメントを3個に合わせ、完了済みのTODOと起動に関するコメントを整理し、JSONの改行を整えた。学習用に追記した説明は保持した。

実装後の関連テストとして、既存の仮想環境で次を実行した。以下はCodexによる確認であり、利用者による実APIの動作確認とは区別する。

```bash
uv run --no-sync pytest -q tests/test_mcp_server.py tests/test_tools.py
```

```text
13 passed in 1.91s
```

さらに、Codexがローカルの用語集MCPサーバーを起動し、MCPクライアントから直接呼び出して以下を確認した。

- 用語集検索・講義要点取得・クイズ作成の3ツールが公開されていること。
- `get_lecture_summary(lecture=2)` が第2回の要点を返すこと。
- `make_quiz(lecture=99)` が「第99回の用語は見つかりませんでした。」を返すこと。
- `make_quiz(lecture=2)` が問題と答えを含むJSONを返すこと。

直接呼び出し3件はすべて成功した。Gemini API・fetch・AWS Knowledgeはこの確認では呼んでいない。解答内のTOML・JSON例の構文と、`git diff --check` も確認した。

最初のPR準備では、第2回の既存テスト準備エラー5件を今回の変更範囲から外し、未修正のまま記録した。その後、利用者が修正も依頼したため、以下のように別ブランチで対応した。基礎時点の実測結果は、後日の成功結果で上書きしない。

### 既存エラーの追加修正（別PR）

利用者の依頼を受け、Codexが `fix/lec02-glossary-tests` ブランチで第2回のテスト入力を修正した。現在の65語の教材用語集と、当時の58語から作った学習データを組み合わせていたことが原因だった。テストを実験当時の保存済み入力一式で検証するように直し、過去の実験結果に記録された入力ハッシュと照合するテストも2件追加した。現在の教材や過去の実験結果は変更していない。

修正コミットは `adac1cb`、自分のforkのmain宛ての修正PRは [#5](https://github.com/ishiguromaoto12/lecture-ai-engineering-2026/pull/5)。修正ブランチでCodexが実行した全体テストは `79 passed in 2.37s` だった。

さらに、lec06の内容と修正ブランチの差分を組み合わせた一時コピーを作り、同じAPI不要の全体テストを実行して `79 passed in 2.42s` を確認した。この時点では実際のlec06やmainをマージした結果ではなかった。第2回の修正と第6回の課題は別PRで管理し、第6回のPRは当初、修正PRの取り込み待ちとしてDraftで作成した。

その後、2026年11月29日に利用者がGitHubでPR #5をmainへマージした。Codexがマージ結果を確認し、`origin/main` の修正を実際のlec06へ競合なく取り込んだ。既存の仮想環境で `uv run --no-sync pytest -q` を再実行し、`79 passed in 2.31s` を確認した。実APIは呼んでいない。この確認でテスト修正の取り込み待ちは解消した。
