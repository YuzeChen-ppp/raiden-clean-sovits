# Model Card — raiden_clean（GPT-SoVITS v1，e4_s192）

## 基本信息

| 项 | 值 |
|---|---|
| 模型类型 | GPT-SoVITS v1 SoVITS (S2) 微调权重；GPT (S1) 不微调 |
| 推荐权重 | `weights/raiden_clean_e4_s192.pth`（84,931,613 bytes，SHA-256 `886f45428012dd91ba183a1e053708a6753797b1956a0ec717875ed4d7b53408`） |
| 备选权重 | epoch 8（本仓库未分发；`raiden_clean_e8_s384.pth`，84,932,288 bytes） |
| 参考音频 | `reference/raiden_clean_ref.wav`（4.39 s，32 kHz，单声道，16 bit PCM，峰值 −3.0 dBFS） |
| 参考文本 | `既是彼此无可替代的友人，又不愿将感情置于台面。` |
| 预训练 | S2 初始化：`s2G488k.pth` + `s2D488k.pth`；S1：`s1bert25hz-2kh-longer-epoch=68e-step=50232.ckpt`（v1，冻结） |
| 许可 | 非商业（`LICENSE-MODEL.md`）；代码 MIT |

## 训练数据（不随仓库分发）

- 192 条中文语音，合计 931.639 s：录屏 68 条（305.730 s）+ AquaV/genshin-voices-separated 124 条（625.909 s）；复听评级 A 98 / B 94。
- 仅来自本实验清洗台账 `data_manifest.csv` 中“是否训练=是”的片段；预处理：`3-bert`、`4-cnhubert`、`5-wav32k` 各 192 个，`6-name2semantic.tsv` 192 条。

## 训练配置

- GPT-SoVITS v1；`epochs=12`、`batch_size=4`、`learning_rate=0.0001`、`fp16_run=true`、`seed=1234`、`log_interval=10`、`save_every_epoch=1`、`if_save_latest=true`、`if_save_every_weights=true`。
- 48 step/epoch，共 576 step；每个 epoch 保存独立权重 `raiden_clean_e{1..12}_s{48..576}.pth`；未 OOM，未使用 bs2。
- 训练环境：RTX 4060 Laptop 8 GB，torch 2.0.0+cu118，Python 3.9.13（GPT-SoVITS `v3lora-20250228` 训练包 runtime）。

## 评测（2026-12-27）

- 协议：10 句固定文本 × seed 17/43/91 × epoch 4/6/8/10/12 = 150 条；`top_k=15, top_p=1.0, temperature=1.0, speed=1.0`；离线直接解码（不附加 300 ms 静音）。
- 五个候选共用同一参考音频、同一 base GPT、同一组 GPT 语义 token 与同一 S2 解码噪声（配对设计），因此差异来自 S2 权重。
- ASR：本地 Paraformer large（非时间戳版，150 条时间戳均为空，`tail_event_risk` 记为不可判，不计为通过）。
- 汇总（每候选 30 条）：

| epoch | CER | 完整朗读率 | 缺字/多字/替换 | 句尾气声风险 | 长停顿风险 | 噪声风险 | duration_cv | pitch_cv | spread (dB) | 频谱-参考余弦 |
|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 4 | 0.0171 | 24/30 | 1 / 5 / 0 | 1 | 3 | 1 | 0.1359 | 0.0323 | 0.737 | 0.9460 |
| 6 | 0.0285 | 21/30 | 1 / 6 / 3 | 2 | 3 | 2 | 0.1383 | 0.0348 | 0.802 | 0.9383 |
| 8 | 0.0171 | 24/30 | 0 / 5 / 1 | 2 | 2 | 1 | 0.1342 | 0.0334 | 0.796 | 0.9425 |
| 10 | 0.0228 | 22/30 | 1 / 6 / 1 | 0 | 3 | 2 | 0.1370 | 0.0357 | 0.830 | 0.9214 |
| 12 | 0.0228 | 22/30 | 1 / 6 / 1 | 1 | 3 | 2 | 0.1354 | 0.0327 | 0.793 | 0.9428 |

- 选择 e4：CER/完整率并列最佳、替换 0、三项稳定性最低、频谱-参考余弦最高、句尾气声仅 1 条 140 ms。备选 e8：t01 seed017 唯一完整识别，但尾段最长 350 ms。

## 已知局限

- 未做人工听感评测；以上只是 ASR 文本与声学统计。
- 每候选仅 30 条固定文本（10 句 × 3 seed），声学排名有采样方差。
- 部分样本在句首被 ASR 多识别出语气词（啊/哼/唉/哎），可能为真实插入音或起音气声误识；换 seed 可得到不同版本。
- 训练数据只有约 15.5 分钟，覆盖角色有限；跨文本/跨语种/跨参考音频的泛化未测试。
- 非商业用途；版权/声音权益归原权利人（详见 `LICENSE-MODEL.md`）。