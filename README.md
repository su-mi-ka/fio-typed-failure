# fio-typed-failure

道具の返りを、**字面ではなく型で「失敗」と分かる**ようにする小さな部品です。

`失敗` is a `str` subclass. A tool can keep returning text, and callers can still tell a failure
from a success with `isinstance` — without parsing the message.

自律エージェント「フィオ」の中で使っている部品を、そのまま切り出した物です。

## なぜ

例外を捕まえて文字列で返すと、上位は「受け取れた」を「成功した」と記録します。
成功も失敗も同じ `str` なら、上位は本文の字面から失敗を推測するしかなく、推測は報告より鋭くなれません。

## 使い方

```python
from typed_failure import 失敗, 失敗か, 添え書き

def read_config(path):
    try:
        return open(path, encoding="utf-8").read()
    except Exception as e:
        return 失敗(f"読めない: {e}")     # 種類は捕まえた例外から決まる

r = read_config("missing.toml")
失敗か(r)      # True
r.種類         # "入力"（FileNotFoundError で道の誤り）
添え書き(r)    # "〔失敗・入力〕引数が合っていない。直して呼び直せば通りうる。"
```

| 種類 | 意味 |
|---|---|
| 環境 | この機体に部品が無い（モジュール・実行ファイル・OS の機能） |
| 入力 | 引数が読めない・形が違う。直して呼び直せば通りうる |
| 外部 | 相手（ネット・別プロセス・API）に届かない・断られた |
| 時間切れ | 返事が来なかった。**実行されなかったとは限らない** |
| 内部 | それ以外（道具自身の不具合の可能性） |
| 中身 | 読めた形で返ったが本文が無い・化けている |
| 中断 | 途中で止められた。どこまで効いたかは分からない |

- `失敗` は `str` の子なので、連結・スライス・ログはそのまま通ります。加工した結果（`失敗 + "…"`）は素の `str` に戻るので、判定は返った直後に一度だけ行ってください。
- `失敗か()` は型の名前と `__module__` で見ます。モジュールを `reload` した後でも、前の代の型で作られた返りを見落としません。

## テスト

```
pip install -e .[dev]
pytest
```

依存はありません（標準ライブラリだけ）。

## License

MIT
