# Mate Ledger v0.2

確認状態と推論確度を分けて記録する独立した実験用ツールです。ゲーム本体への組み込みはありません。Python 3.9 以降と標準ライブラリの sqlite3 を使用します。

このディレクトリで次を実行します。

```sh
python3 -m unittest
work=$(mktemp -d) || exit 1
python3 ledger.py "$work/demo.db" assess pending.json
python3 ledger.py "$work/demo.db" assess confirmed.json
python3 ledger.py "$work/demo.db" verify
python3 ledger.py "$work/demo.db" restore 1 "$work/original.json"
cmp pending.json "$work/original.json"
```

架空の予備端末が棚にあるかを追跡します。返却記録だけの段階では UNKNOWN のまま調査候補が出ます。点検票を追加すると、その棚と点検時点に限り TRUE になります。2件目は親ID 1を参照するため、新規DBで試してください。sample.json は丸め処理の情報損失を記録する add 用の例です。

確認状態・根拠・確度は入力者が指定します。プログラムは記録の整合性を検査し、行動候補を返します。資料の真偽判定や外部操作は行いません。

assess は入力原文も平文で保存します。実データや復元先はリポジトリ外に置いてください。追記制限とチェックサムは誤操作や破損の検出用です。DBを書き換えられる相手に対する改ざん防止機能はありません。
