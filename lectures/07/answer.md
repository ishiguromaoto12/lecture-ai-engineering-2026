# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：`Plan: 36 to add, 0 to change, 0 to destroy.`
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "brxEawySDbKyPxuBaYHMWxOTTst568fAsfmeVyulcu0="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：`Apply complete! Resources: 36 added, 0 changed, 0 destroyed.`
- STEP 4 の `cloudfront_distribution_id`：`E1OAMYE56AH88V`
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：`HTTP/2 401`
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```text
2026-12-06T16:01:01.261000+00:00 2026/12/06/[$LATEST]67251c1198d642f5b132289729816299 Using model: us.amazon.nova-lite-v1:0
2026-12-06T16:01:02.311000+00:00 2026/12/06/[$LATEST]67251c1198d642f5b132289729816299 Bedrock response: {"output": {"message": {"content": [{"text": "こんにちは！今日はどんなことをお手伝いできるでしょうか？質問があれば何でもどうぞ。😊"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 2, "outputTokens": 23, "totalTokens": 25, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-06T16:01:02.321000+00:00 2026/12/06/[$LATEST]67251c1198d642f5b132289729816299 REPORT RequestId: b0cb0222-c1bc-4306-9c24-975f08f7cc56  Duration: 2868.95 ms    Billed Duration: 3205 ms        Memory Size: 128 MB   Max Memory Used: 90 MB  Init Duration: 335.33 ms
```

- 気づき・疑問：ブラウザでログインして送った質問には Nova Lite の回答が返り、ログで入力 2 トークン・出力 23 トークンを確認できた。
- 作業の分担：ターミナルでのコマンド実行とブラウザでの確認は受講者が行い、Codex が結果の整理と記入を行った。

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：実装
- やったこと：AWS にチャットアプリをデプロイし、ブラウザでのログインと回答、未認証の API 呼び出し、Lambda のログを確認した。`terraform state list` でリソースの一覧を取得した。
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：
  - **動作**　2026年12月7日 01:01（日本時間）のログでは、Amazon Nova Lite（`us.amazon.nova-lite-v1:0`）が回答した。入力 2 トークン・出力 23 トークンで、Lambda の実行時間は 2,868.95 ms、初期化時間は 335.33 ms だった。
  - **公開範囲**　CloudFront の URL にアクセスするとログイン画面が開く。チャット用の `POST /chat` には Cognito の認証が必要で、ログイン情報を付けずに送信すると `HTTP/2 401` が返った。Cognito は管理者によるユーザー作成だけを許可する設定で、`allowed_emails` に指定して招待した利用者がログインできる。
  - **構成**　`terraform state list` で確認した主なリソースは次のとおり。
    - 画面の配信（CloudFront） `aws_cloudfront_distribution.website`
    - 画面ファイルの保存（S3） `aws_s3_bucket.website` と `aws_s3_object` の画面ファイル
    - 認証（Cognito） `aws_cognito_user_pool.chatbot`・`aws_cognito_user_pool_client.chatbot`・`aws_cognito_user.allowed[0]`
    - API の入口（API Gateway） `aws_api_gateway_rest_api.chatbot`・`aws_api_gateway_authorizer.cognito`
    - アプリの処理（Lambda） `aws_lambda_function.chat`
    - 回答の生成（Bedrock） Lambda が Nova Lite を呼び出す。呼び出し権限は `aws_iam_role_policy.chat_lambda_bedrock` にある。
    - ログ（CloudWatch Logs） `aws_cloudwatch_log_group.chat_lambda`
  - **月額試算**　教材の例に沿い、100 人が 1 日 10 回、月 20 日使うとして **月 20,000 回**。ログで確認した 1 回あたり入力 2・出力 23 トークンを全リクエストに当てはめると、月の入力は 40,000 トークン、出力は 460,000 トークンになる。バージニア北部（`us-east-1`）の Nova Lite のオンデマンド単価は、1,000 トークンあたり入力 **0.00006 USD**、出力 **0.00024 USD**。`(40,000 ÷ 1,000 × 0.00006) + (460,000 ÷ 1,000 × 0.00024) = 0.1128 USD/月`。[AWS 公開料金表（バージニア北部）](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrock/current/us-east-1/index.json)
  - **試算の範囲**　Bedrock の推論分のみを、無料枠・クレジット適用前の単価で計算した。Lambda、API Gateway、CloudFront、S3、Cognito、CloudWatch Logs の費用は別途かかり得る。AWS Free Tier のクレジットはアカウントの条件や対象サービスによって適用される。講座用アカウントでの適用状況は未確認。[AWS Free Tier の条件](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier.html)
- AI ツールを使った箇所と、自分で確かめた範囲：受講者が AWS CLI・Terraform の実行とブラウザでの動作確認を行った。Codex が結果の整理、公式単価の調査と試算、入力欄の文言の変更とローカルでのビルド、保存した計画の差分確認、`answer.md` への記入を行った。
- 気づき・疑問：月額試算は短い応答 1 回のログを前提にしている。長い質問や会話履歴を含む入力が増える場合は、実際の入力・出力トークン数を測り直す必要がある。

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：`simplechat/frontend/src/App.jsx` の入力欄の `placeholder` を「メッセージを入力...」から「AIに質問してみましょう」に変更した。初めて開いた利用者に、チャット欄で何ができるかを伝えるため。
- plan の差分（最後の行と、変わるリソース）：`Plan: 1 to add, 1 to change, 1 to destroy.`。`aws_s3_object.frontend["assets/index-a2D4mM8e.js"]` を作成し、`aws_s3_object.frontend["assets/index-Y9S7VBKr.js"]` を削除する。`aws_s3_object.index_html` は新しい JavaScript を参照するよう更新する。適用結果は `Apply complete! Resources: 1 added, 1 changed, 1 destroyed.`。
- 変更の前後の結果（同じ質問での違い）：変更前の配信ファイルには「メッセージを入力...」が含まれていた。再デプロイ後、ブラウザの入力欄が「AIに質問してみましょう」に変わり、`こんにちは` を送ると「こんにちは！今日はどのようなお手伝いが必要ですか？何か質問や話したいことがありましたら、お気軽に教えてくださいね。」と回答が返った。
- 戻し方と、戻した結果：`App.jsx` の文言を元に戻し、`simplechat/frontend` で `npm run build` を実行した。変更前の `assets/index-Y9S7VBKr.js` が生成され、元の文言を含むことを確認した。`terraform plan -out=day7-ui-restore.tfplan` で `Plan: 1 to add, 1 to change, 1 to destroy.` を確認し、`terraform apply day7-ui-restore.tfplan` を実行した。`Apply complete! Resources: 1 added, 1 changed, 1 destroyed.` と表示され、元の JavaScript の再作成、変更後の JavaScript の削除、`index.html` の更新が完了した。公開画面の入力欄が「メッセージを入力...」に戻り、同じ `こんにちは` に「こんにちは！今日はどのようなお手伝いをしましょうか？何か質問や話したいことがあれば、いつでも聞いてくださいね。元気に過ごせていますか？」と返答があった。

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：
- API の仕様（認証・リクエストとレスポンスの形）：
- API キーの渡し方：
- 観測した失敗と、その原因・修正の根拠：
- 動作の結果（Lambda のログなど）：
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：
- 2-1 Green の変更：
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
- 2-1 切り替えたか、切り戻したか、その理由：
- 2-1 切り戻しにかかった時間：
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
- 2-2 使った AI と、指示（貼り付け）：
- 2-2 ① デプロイの報告と、自分の判断：
- 2-2 ② カナリアの状況の報告と、自分の判断：
- 2-2 ③ 切り替えの報告と、自分の判断：
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済
- `terraform destroy` の最後の行：`Destroy complete! Resources: 36 destroyed.`
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：`バケット simplechat-tfstate-<ACCOUNT_ID>-us-east-1 を削除しました。`
- 補足：Mac 標準の Bash では AWS CLI の引数が正しく渡らなかったため、Codex が削除対象の JSON を先に取得する形にスクリプトを修正した。受講者が再実行して、16 件のバージョンと 9 件の削除マーカーを削除し、バケットを削除した。
