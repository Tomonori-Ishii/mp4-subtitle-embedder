# mp4-subtitle-embedder
mp4-subtitle-embedder

mp4 の音声をローカルで文字起こしし、字幕トラックを追加した新しい mp4 を作るコマンドラインツールです。

- 文字起こしは [faster-whisper](https://github.com/SYSTRAN/faster-whisper)（モデル `small`、CPU で実行）。音声は外部に送りません。
- 字幕は `mov_text` 形式の字幕トラックとして追加します。映像や字幕には焼き込みません。
- 追加した字幕は既定ではオフです。既存の字幕トラックは残ります。
- 元の mp4 は変更しません。

## 必要なもの

- Python 3.13 以上
- [uv](https://docs.astral.sh/uv/)
- ffmpeg と ffprobe（`PATH` 上にあること）


