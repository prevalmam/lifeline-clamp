# lifeline-clamp

**lifeline-clamp** は，PlantUMLで生成されたSVG（`.svg`）形式のシーケンス図ファイルから，
ライフラインの位置を固定したHTML ビューアー一式を生成するツールです。

## 1.なぜ作ったか
PlantUML でシーケンス図を作成する際ライフラインの描画が上部で固定されるため，
縦に長いシーケンス図になるとライフラインが見えなくなり，図の内容が把握しづらくなります。
この問題を解決するために，ライフラインの位置を固定したHTML ビューアーを生成するツールを作成しました。

## 2.対象とする環境

本ツールは以下の環境で動作確認を行っています。

- **OS**: Windows 10 / 11（※ macOS / Linux でも Python が動作すれば利用可能）
- **Python**: 3.10 〜 3.12
- **必要ライブラリ**
  - `なし`（標準ライブラリのみ使用）  
- **入力ファイル**: PlantUMLで生成されたSVG（`.svg`）形式のシーケンス図ファイル  
- **出力**: ライフラインが固定されたHTML ビューアー一式  

---

## 3.クイックスタート

### 3.1. EXE版を使う

#### 3.1.1. ダウンロード
Windows 向けの実行ファイル（exe）は  
GitHub Releases ページからダウンロードできます。

➡ **[Releases ページはこちら](https://github.com/prevalmam/lifeline-clamp/releases)**

最新バージョンの Assets から  
`lifeline-clamp.exe` をダウンロードしてください。

#### 3.1.2. SHA-256（検証用）

配布している実行ファイルの SHA-256 ハッシュ値は  
Releases の Assets に含まれる `SHA256SUMS.txt` に記載しています。

ダウンロード後、以下のコマンドで検証できます。

```powershell
certutil -hashfile lifeline-clamp.exe SHA256
```
出力されたハッシュ値が SHA256SUMS.txt に記載されている値と一致すれば、
ファイルが改ざんされていないことを確認できます。

### 3.2. ソースコードから使う

#### 3.2.1. git clone + pip install
次に示すコマンドを実行して，ソースコードをクローンし，pip でインストールします。

```powershell
git clone https://github.com/prevalmam/lifeline-clamp.git
cd lifeline_clamp
pip install .
```

#### 3.2.2. 使い方

1. PlantUMLで生成されたSVG（`.svg`）形式のシーケンス図ファイルを準備します。
2. コマンドラインから以下を実行します。

```powershell
llclamp
```
3. 起動後にディレクトリを選択すると，そのディレクトリ内の `.svg` ファイルを再帰的に処理し， HTML ビューアー一式を生成します。


