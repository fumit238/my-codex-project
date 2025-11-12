# バイト向けシフト表ジェネレーター

このリポジトリには、パート・アルバイトスタッフのシフト表を自動生成するためのシンプルなコマンドラインツールが含まれています。従業員の希望や勤務可能なシフト、1シフトあたりに必要な人数を設定ファイルにまとめることで、均等に割り当てられたシフト表を生成できます。

## 特徴

- YAML または JSON 形式の設定ファイルに対応
- 希望シフトを考慮したバランスの良い割り当てロジック
- 生成結果を表形式で表示、任意で CSV に書き出し

## 使い方

1. Python 3.10 以上を用意します。
2. 必要に応じて依存関係をインストールします。

```bash
pip install -r requirements.txt
```

> **メモ:** YAML 形式の設定ファイルを読み込むには `PyYAML` が必要です。

3. サンプル設定ファイルをコピーして編集します。

```bash
cp examples/sample_schedule.yaml my_schedule.yaml
```

4. CLI からスケジュールを生成します。

```bash
python -m shift_scheduler.cli my_schedule.yaml
```

CSV として保存したい場合は `--output` オプションを指定します。

```bash
python -m shift_scheduler.cli my_schedule.yaml --output schedule.csv
```

## 設定ファイルのフォーマット

`shifts` と `employees` の 2 つのセクションで構成されます。

```yaml
shifts:
  - id: mon-morning
    day: 月
    label: "09:00-13:00"
    required: 2

employees:
  - name: 佐藤
    availability:
      - mon-morning
    preferred_shifts:
      - mon-morning
    max_shifts: 3
    min_shifts: 1
```

- **id**: シフトを一意に識別する ID。
- **day** / **label**: シフトが担当する曜日と表示名。
- **required**: シフトに必要な人数。
- **availability**: 従業員が勤務可能なシフト ID のリスト。
- **preferred_shifts**: 希望するシフト ID のリスト。希望が多いほど優先的に割り当てられます。
- **max_shifts**: 1 週間で割り当て可能な最大シフト数 (省略可)。
- **min_shifts**: 必ず割り当てたい最低シフト数 (省略可)。

## スケジューリングロジックの概要

1. シフトごとに勤務可能な従業員を抽出。
2. 割り当て済みのシフト数が少ない人を優先し、希望シフトを考慮して並び替え。
3. 必要人数分を順番に割り当て。
4. 最終的に最低シフト数の条件を満たしているか検証。

条件を満たす組み合わせが存在しない場合はエラーとして終了します。

## テストと拡張

- 従業員タグやシフトタグを活用するなど、さらなる制約を追加する余地があります。
- より複雑な要件には線形計画法や最適化ライブラリの導入を検討してください。

このツールがシフト作成の効率化に役立てば幸いです。
