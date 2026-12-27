# 给朋友的提示词 / 一键复制

## 可直接发给朋友的介绍

```text
我把我调的「雷电将军」音色开源了（GPT-SoVITS v1，B1 版，GPT 第 1 轮 + SoVITS 第 4 轮）：
https://github.com/YuzeChen-ppp/raiden-clean-sovits

只能非商业使用（个人学习、研究、同人分享都行；禁止付费配音、直播打赏、广告、付费 TTS 服务、商品化等任何商业用途）。角色和声音的版权归米哈游和原配音演员，和官方无关。

用法（Windows，需要先有一个 GPT-SoVITS 整合包，推荐 GPT-SoVITS-v3lora-20250228 那个包）：
1）安装 Git LFS，运行 git lfs install，再运行 git clone https://github.com/YuzeChen-ppp/raiden-clean-sovits.git
2）进入仓库目录，运行 git lfs pull，再用 GPT-SoVITS 整合包的 runtime\python.exe 运行：
   D:\GPT-SoVITS\runtime\python.exe -B -u tts.py --gptsovits D:\GPT-SoVITS --text "旅行者，你终于来了。稻妻的雨，已经停了。" -o out.wav
3）长文：把文本存成 UTF-8 的 article.txt，然后
   D:\GPT-SoVITS\runtime\python.exe -B -u tts.py --gptsovits D:\GPT-SoVITS --text-file article.txt -o article.wav

默认 seed 43；想换语气/语速/停顿可以加 --seed 17 或 --seed 101。第一次加载模型需要等待；需要 NVIDIA 显卡。生成的是 32 kHz 单声道 wav，不加 300 ms 尾巴静音；长文会按段落自动分段。仓库里有 README.md、MODEL_CARD.md、samples/ 示例音频；用的时候请标注“AI 生成”，别冒充官方，也别商用。
```

## 给 AI 助手用的提示词（复制给帮朋友操作的 AI）

```text
请帮我用这个开源仓库在本机合成配音：https://github.com/YuzeChen-ppp/raiden-clean-sovits
要求：
1. 先检查我机器上的 GPT-SoVITS 整合包目录（我告诉你路径，例如 D:\GPT-SoVITS；版本最好是 GPT-SoVITS-v3lora-20250228），确认 runtime\python.exe、api.py、GPT_SoVITS\pretrained_models\s1bert25hz-2kh-longer-epoch=68e-step=50232.ckpt、s2G488k.pth、s2D488k.pth、chinese-roberta-wwm-ext-large、chinese-hubert-base 都存在。
2. 确认 Git LFS 已安装并初始化，再克隆或更新仓库 https://github.com/YuzeChen-ppp/raiden-clean-sovits 到本地，运行 git lfs pull 并确认 S1 文件大小为 155079027 字节。不要改动 weights/ 和 reference/ 的默认位置。
3. 用整合包的 runtime\python.exe 运行仓库里的 tts.py：
   runtime\python.exe -B -u tts.py --gptsovits <整合包路径> --text "<要读的文本>" -o <输出.wav> --seed 43
   如果文本很长，先存成 UTF-8 的 txt 文件，再用 --text-file。
4. 默认 B1 使用 weights/raiden_B_s1-e1.ckpt、weights/raiden_clean_e4_s192.pth、参考音频 reference/ref1.wav、参考文本 reference/ref1.txt、seed 43。要换版本可加 --seed 17 / 101 / 7；不要修改模型权重文件。
5. 生成后检查输出：32 kHz、单声道、16-bit PCM 的 wav 是否生成成功、时长是否合理；不成功时把完整报错发给我。
6. 我要合成的文本是：
   <在这里粘贴文本>
注意：这个仓库只允许非商业用途（禁止商用），生成的音频请标注“AI 生成 / 非官方”，不要用于冒充官方、商业配音或误导他人。
```
