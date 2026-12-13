# mp4-subtitle-embedder
mp4-subtitle-embedder

mp4 の音声をローカルで文字起こしし、字幕トラックを追加した新しい mp4 を作るコマンドラインツールです。

- 文字起こしは [faster-whisper](https://github.com/SYSTRAN/faster-whisper)（モデル `small`、CPU で実行）。音声は外部に送りません。
  - 注意: 初回実行時のみ、モデル `small` を Hugging Face からダウンロードします。ダウンロードされるのはモデルだけで、音声は送りません。モデルは Hugging Face のキャッシュ（通常は `~/.cache/huggingface`）に保存され、2 回目以降はダウンロードしません。
- 字幕は `mov_text` 形式の字幕トラックとして追加します。映像や字幕には焼き込みません。
- 追加した字幕は既定ではオフです。既存の字幕トラックは残ります。
- 元の mp4 は変更しません。

## 必要なもの

- Python 3.13 以上
- [uv](https://docs.astral.sh/uv/)
- ffmpeg と ffprobe（`PATH` 上にあること）

## ライセンス

本ツールは非商用での利用に限ります。翻訳には [NLLB-200](https://huggingface.co/facebook/nllb-200-distilled-600M)（CC-BY-NC 4.0）を使うため、そのライセンスに従います。起動時にも同じ注意を表示します。

## 初回の準備（翻訳モデルの変換）

翻訳モデルは、利用者が 1 回だけ変換します。変換済みのモデルは配布していません。

1. 変換を実行します（初回はモデルのダウンロードがあり、数分かかります）。

   ```bash
   uv run --group convert python scripts/convert_nllb.py
   ```

2. 変換後のモデルは `~/.cache/mp4-subtitle-embedder/nllb-200-distilled-600m-ct2` に保存されます。別の場所に保存する場合は、`--output` で指定します。
3. 既にある場合は上書きされません。作り直すときだけ `--force` を付けてください。

変換には約 2.5 GB のダウンロードと、一時的に多くのメモリを使う処理があります。


