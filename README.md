# raiden_clean — 雷电将军 GPT-SoVITS v1 音色模型（非商用）

> **⛔ 禁止商用**：本项目仅供个人学习、研究与非商业同人使用。禁止付费配音、直播打赏、广告、付费 TTS 服务/API、商品化及其他任何商业用途。
> 《原神》及角色“雷电将军”的著作权、商标权归米哈游（miHoYo）所有；声音来自原配音演员。本项目与官方无关，未获官方授权或背书。详见 [LICENSE-MODEL.md](LICENSE-MODEL.md)。

## B1 · 中文日常对话

新版默认使用微调后的 **GPT 第 1 轮 + SoVITS 第 4 轮 + 日常参考 ref1**。保留旧版声线，运行时加 `--preset legacy` 即可切换。

**[试听 B1（26 秒）](samples/B1_seed43.wav)**　·　[新旧对比（每句先旧后新）](samples/before_after_seed43.wav)　·　[模型卡和复测结果](MODEL_CARD.md)

对比音频固定 seed 43，依次朗读“这件事，你真的想清楚了吗？”“太好了，我们终于赶上了！”“不用着急，等大家都到齐了再说。”示例由独立推理的句子加间隔拼成。仓库中另两条数字、书店长文示例使用旧版参数。合成音频为 AI 生成，非官方。

### 1. 获取权重

需要 Git 和 Git LFS。S1 通过 LFS 存储，大小约 155 MB。直接下载源码 ZIP 可能只得到指针文件。新用户可运行

```bat
git lfs install
git clone https://github.com/YuzeChen-ppp/raiden-clean-sovits.git
cd raiden-clean-sovits
git lfs pull
```

已有仓库可在工作区干净时运行 `git lfs install`、`git pull --ff-only` 和 `git lfs pull`。若遇到历史分叉，请保留原目录，另行克隆。

### 2. 合成

需要可运行 v1 的 [GPT-SoVITS](https://github.com/RVC-Boss/GPT-SoVITS) Windows 整合包和 NVIDIA CUDA 显卡。实测版本为 `GPT-SoVITS-v3lora-20250228`，Python 3.9、torch 2.0.0+cu118、RTX 4060 Laptop 8 GB。请保留整合包的 `api.py`、`runtime`、`GPT_SoVITS` 和预训练模型目录，尤其是中文 RoBERTa 和 HuBERT。将示例目录改成自己的整合包路径。

```bat
set "GPT_SOVITS_HOME=D:\GPT-SoVITS"
"%GPT_SOVITS_HOME%\runtime\python.exe" -B -u tts.py --text "这件事，你真的想清楚了吗？" -o out.wav
```

长文请保存成 UTF-8 文本，可带换行。

```bat
"%GPT_SOVITS_HOME%\runtime\python.exe" -B -u tts.py --text-file article.txt -o article.wav
```

离线解码写出 32 kHz 单声道 PCM16 WAV 和同名 JSON。输出末尾不追加 300 ms 静音。段间插入 550 ms，段内分块插入 220 ms。单个超长句可能触及模型生成上限，建议加句号分段。JSON 含本机路径和输入文本，分享前请检查。

### 3. 参数与参考

| 参数 | 默认值 | 用途 |
|---|---|---|
| `--gptsovits` | `GPT_SOVITS_HOME` | 整合包目录 |
| `--preset` | `b1` | `legacy` 需要整合包内原版 v1 S1 |
| `--s1` | `weights/raiden_B_s1-e1.ckpt` | GPT 权重 |
| `--weight` | `weights/raiden_clean_e4_s192.pth` | SoVITS 权重 |
| `--ref` 与 `--prompt-file` | `reference/ref1.wav` 与 `reference/ref1.txt` | 自定义时一起指定，逐字对应 |
| `--seed` | 43 | 可试 17 或 91。B1 每次调用设一次，旧版每块重设 |
| `--speed` | 1.0 | 语速 |
| `--max-chars` | 120 | 按句合并的目标上限 |
| `-o` | `output.wav` | WAV 输出路径 |

B1 参考文本为「机会难得，手边也有茶具。不如就由我来试着泡一壶茶吧。」采样使用 top_k 10、top_p 0.9、temperature 0.85、noise_scale 0.4。单独替换 S2 无法复现 B1。

固定 10 句 × 3 个 seed 的回识不一致数由旧版 6 条降至 0 条。日常语气更明亮，部分警告句仍偏平。小样本结果不能保证任意文本都没有气声、吞字或电子感。

## 许可

- 代码（`tts.py` 等）：MIT，见 [LICENSE](LICENSE)。
- 模型权重、参考音频、示例音频、模型卡：**非商业许可**，见 [LICENSE-MODEL.md](LICENSE-MODEL.md)。
- GPT-SoVITS 及其预训练模型：遵循上游仓库（MIT）及原作者的说明。

## 致谢

- [GPT-SoVITS](https://github.com/RVC-Boss/GPT-SoVITS)（MIT）及其预训练模型作者。
- 音频素材来源：本实验清洗后的录屏片段与 AquaV/genshin-voices-separated 数据集（原素材不随仓库分发；权利归原权利人）。
