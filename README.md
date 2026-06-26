# 研修用ダミー利用者データ生成アプリ

医療・介護職向けAI研修で使う、架空の利用者データを生成するFlaskアプリです。
生成される氏名・住所はFakerによるダミーデータであり、実在の個人情報を使用しません。

## 起動方法

PowerShellでこのフォルダを開き、以下を実行します。

```powershell
.\.venv\Scripts\python.exe app.py
```

起動したら、ブラウザで以下を開きます。

```text
http://127.0.0.1:5000/
```

## 初回セットアップ

依存ライブラリが入っていない場合は、先に以下を実行します。

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

その後、起動します。

```powershell
.\.venv\Scripts\python.exe app.py
```

## 使い方

1. 生成人数を入力します。指定できる人数は1〜5000人です。
2. 必要に応じて「住所を含める」「要介護度を含める」にチェックします。
3. 「プレビューを生成」を押すと、画面に表形式で表示されます。
4. プレビュー確認後、「CSVダウンロード」を押すとCSVファイルを保存できます。

CSVは文字化け防止のため、UTF-8 with BOMで出力されます。

## ファイル構成

```text
app.py
requirements.txt
templates/
  index.html
```
