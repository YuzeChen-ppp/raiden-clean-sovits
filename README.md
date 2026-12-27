# raiden_clean — 雷电将军 GPT-SoVITS v1 音色模型（非商用）

> **⛔ 禁止商用**：本项目仅供个人学习、研究与非商业同人使用。禁止付费配音、直播打赏、广告、付费 TTS 服务/API、商品化及其他任何商业用途。
> 《原神》及角色“雷电将军”的著作权、商标权归米哈游（miHoYo）所有；声音来自原配音演员。本项目与官方无关，未获官方授权或背书。详见 [LICENSE-MODEL.md](LICENSE-MODEL.md)。

这是一个“雷电将军 raiden_clean”音色实验的开源发行版：基于 **GPT-SoVITS v1**，只微调 S2（SoVITS）解码器，GPT 使用未微调的官方 v1 预训练 S1。仓库只带推荐的 **epoch 4** 权重（`weights/raiden_clean_e4_s192.pth`），原始训练素材（192 条游戏语音）不随仓库分发。

## 仓库内容

```text
tts.py                  一键 TTS 命令行（短句/长文，自动分段、离线解码、不附加 300 ms 静音）
weights/
  raiden_clean_e4_s192.pth   推荐的 v1 S2 权重（epoch 4 / step 192，约 81 MB）
reference/
  raiden_clean_ref.wav       参考音频（4.39 s，32 kHz 单声道 16 bit，峰值 −3.0 dBFS）
  prompt_text.txt            参考文本：“既是彼此无可替代的友人，又不愿将感情置于台面。”
samples/
  numbers_seed43.wav         示例：“12345，上山打老虎，听得到吗123”（seed 43）
  rainy_night_bookstore_seed43.wav   示例：《雨夜的旧书店》全文朗读（seed 43，约 70.6 s）
MODEL_CARD.md           模型信息、训练参数与评测摘要
LICENSE                 代码 MIT 许可
LICENSE-MODEL.md        模型权重/音频的非商业许可（禁止商用）
```

## 快速开始（Windows）

### 1. 准备 GPT-SoVITS 整合包

本项目依赖 [GPT-SoVITS](https://github.com/RVC-Boss/GPT-SoVITS)（MIT）。下载它的 Windows 整合包（本项目使用 `GPT-SoVITS-v3lora-20250228` 训练包，Python 3.9 + torch 2.0.0+cu118），解压到例如 `D:\GPT-SoVITS`。确认以下目录/文件存在：

```text
D:\GPT-SoVITS\runtime\python.exe
D:\GPT-SoVITS\api.py
D:\GPT-SoVITS\GPT_SoVITS\configs\tts_infer.yaml
D:\GPT-SoVITS\GPT_SoVITS\pretrained_models\s1bert25hz-2kh-longer-epoch=68e-step=50232.ckpt
D:\GPT-SoVITS\GPT_SoVITS\pretrained_models\s2G488k.pth
D:\GPT-SoVITS\GPT_SoVITS\pretrained_models\s2D488k.pth
D:\GPT-SoVITS\GPT_SoVITS\pretrained_models\chinese-roberta-wwm-ext-large\
D:\GPT-SoVITS\GPT_SoVITS\pretrained_models\chinese-hubert-base\
```

（整合包里自带的 pretrained_models 通常已经齐全；如果你的是精简包，请按 GPT-SoVITS 官方说明补齐。）

### 2. 获取本仓库

```bat
git clone https://github.com/YuzeChen-ppp/raiden-clean-sovits.git
cd raiden-clean-sovits
```

### 3. 生成一句试试

```bat
D:\GPT-SoVITS\runtime\python.exe -B -u tts.py --gptsovits D:\GPT-SoVITS --text "旅行者，你终于来了。稻妻的雨，已经停了。" -o out.wav
```

默认使用 `weights/raiden_clean_e4_s192.pth`、`reference/raiden_clean_ref.wav` 和 **seed 43**。首次运行会把模型加载到内存，约 10–20 秒；之后每条按文本长度再需几秒到几十秒。

### 4. 朗读长文

把文章保存为 UTF-8 的 `article.txt`（可以带换行分段），然后：

```bat
D:\GPT-SoVITS\runtime\python.exe -B -u tts.py --gptsovits D:\GPT-SoVITS --text-file article.txt -o article.wav
```

长文本会按段落/句子自动切块（默认每块最多 120 字）；**块与块之间的静音是脚本插入的**：段间 550 ms、段内 220 ms，最后一段后不补；块内停顿由模型生成。某块若触及模型单次生成长度上限，会自动按句子再切分。

### 5. 常用参数

| 参数 | 默认 | 说明 |
|---|---|---|
| `--gptsovits` | 环境变量 `GPT_SOVITS_HOME` | GPT-SoVITS 整合包根目录 |
| `--text` / `--text-file` | — | 直接文本 / UTF-8 文本文件（二选一） |
| `-o` / `--out` | `output.wav` | 输出 wav（32 kHz 单声道 16 bit）；同时写同名 `.json` 元数据 |
| `--seed` | `43` | 采样随机种子；换 seed 可得到不同语速/停顿/细节的版本 |
| `--weight` | `weights/raiden_clean_e4_s192.pth` | S2 权重 |
| `--ref` | `reference/raiden_clean_ref.wav` | 参考音频 |
| `--prompt-file` | `reference/prompt_text.txt` | 参考文本（须与参考音频内容一致） |
| `--max-chars` | `120` | 每块最大字数（长文分段） |
| `--speed` | `1.0` | 语速（>1 更快） |

也可以把 `GPT_SOVITS_HOME` 设为整合包目录，然后省略 `--gptsovits`。

## 环境要求

- Windows 10/11，NVIDIA GPU（建议 ≥ 4 GB 显存；实测 RTX 4060 Laptop 8 GB 正常，模型加载 + 推理约 1–2 GB 显存）。
- 使用 GPT-SoVITS 整合包里的 `runtime\python.exe` 运行本脚本（`tts.py` 需要其 torch / transformers / librosa / soundfile 等依赖）。
- 不需要联网（`HF_HUB_OFFLINE=1` / `TRANSFORMERS_OFFLINE=1`），前提是整合包内有上述预训练模型。

## 输出与使用约定

- 输出为 32 kHz、单声道、PCM16 wav，离线直接解码，**不追加 300 ms 静音**。
- 生成音频是对游戏角色声音的模仿。请在发布/分享时标注 **“AI 生成 / 非官方”**，不要用于冒充官方、商业配音、诈骗或误导他人。
- 本模型只允许非商业使用；商业用途请勿使用（详见 `LICENSE-MODEL.md`）。

## 模型信息摘要

- 权重：`weights/raiden_clean_e4_s192.pth`，84,931,613 bytes，SHA-256 `886f45428012dd91ba183a1e053708a6753797b1956a0ec717875ed4d7b53408`。
- GPT：`s1bert25hz-2kh-longer-epoch=68e-step=50232.ckpt`（v1，未微调）；S2 从 `s2G488k.pth` + `s2D488k.pth` 起训。
- 训练：12 epoch、`batch_size=4`、`learning_rate=1e-4`、fp16、每 epoch 存权重；共 192 条（931.6 s）素材。完整评测与选择理由见 [MODEL_CARD.md](MODEL_CARD.md)。
- 参考音频：`reference/raiden_clean_ref.wav`，4.39 s，32 kHz，单声道，16 bit PCM，峰值 −3.0 dBFS。
- 参考文本：`既是彼此无可替代的友人，又不愿将感情置于台面。`

## 已知问题与说明

- **seed 43 只是默认偏好**，不是保证最好：部分句子在 seed 43 下会在句首多出一个语气词（“啊/哼/唉/哎”）或出现较长停顿（这是 GPT 采样层的随机性，与 S2 权重无关）；换一个 `--seed`（如 17、101、7）通常可以得到更干净的版本。
- ASR 会把“稻妻”听成“到期/倒期”等同音字，不代表读错。
- 未做人工听感评测；模型卡中的 CER/稳定性等来自本地 Paraformer 与声学统计，仅供参考。
- 训练素材为游戏角色语音，仅作非商业同人用途；如权利人提出异议，会立即删除相关内容。

## 许可

- 代码（`tts.py` 等）：MIT，见 [LICENSE](LICENSE)。
- 模型权重、参考音频、示例音频、模型卡：**非商业许可**，见 [LICENSE-MODEL.md](LICENSE-MODEL.md)。
- GPT-SoVITS 及其预训练模型：遵循上游仓库（MIT）及原作者的说明。

## 致谢

- [GPT-SoVITS](https://github.com/RVC-Boss/GPT-SoVITS)（MIT）及其预训练模型作者。
- 音频素材来源：本实验清洗后的录屏片段与 AquaV/genshin-voices-separated 数据集（原素材不随仓库分发；权利归原权利人）。
