#!/usr/bin/env python
r"""raiden_clean 非商用 TTS 命令行（GPT-SoVITS v1，B1）。

请使用 GPT-SoVITS 训练包里的 runtime\python.exe 运行，例如：
  D:\GPT-SoVITS\runtime\python.exe -B -u tts.py --gptsovits D:\GPT-SoVITS --text "你好，旅行者。" -o out.wav

说明：
- 默认使用 B1 微调 S1、原 S2 e4、ref1 和 seed 43。--preset legacy 可复现旧参数。
- 离线直接解码（不调用 api.get_tts_wav，所以不会在句尾追加 300 ms 静音）。
- 长文本按段落/句子自动切块；块间停顿是脚本额外插入的（段间 550 ms，段内 220 ms）。
- 若某块触及模型单次长度上限，会自动按句子再切开。
"""
import argparse, hashlib, json, os, random, re, sys, time
from pathlib import Path
import numpy as np

REPO = Path(__file__).resolve().parent
RATE = 32000
PRESETS = {
    'b1': ('ref1.wav', 'ref1.txt', dict(top_k=10, top_p=0.9, temperature=0.85), 0.4),
    'legacy': ('raiden_clean_ref.wav', 'prompt_text.txt', dict(top_k=15, top_p=1.0, temperature=1.0), 0.5),
}
SENT_RE = re.compile(r'[^。！？!?；;…\n]+[。！？!?；;…]*')


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''):
            h.update(block)
    return h.hexdigest()


def split_sentences(paragraph):
    return [m.group(0).strip() for m in SENT_RE.finditer(paragraph) if m.group(0).strip()]


def build_plan(text, max_chars):
    """Return (chunk_texts, gap_ms_after_each_chunk)."""
    paragraphs = [p.strip() for p in re.split(r'\n+', text) if p.strip()]
    plan, gaps = [], []
    for pi, para in enumerate(paragraphs):
        sents = split_sentences(para) or [para]
        chunks, cur = [], ''
        for s in sents:
            if cur and len(cur) + len(s) > max_chars:
                chunks.append(cur)
                cur = s
            else:
                cur += s
        if cur:
            chunks.append(cur)
        for ci, ch in enumerate(chunks):
            plan.append(ch)
            if ci == len(chunks) - 1:
                gaps.append(0 if pi == len(paragraphs) - 1 else 550)
            else:
                gaps.append(220)
    return plan, gaps


def main():
    ap = argparse.ArgumentParser(description='raiden_clean non-commercial TTS (GPT-SoVITS v1).')
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--text', help='text to read')
    g.add_argument('--text-file', help='UTF-8 text file to read (long text allowed)')
    ap.add_argument('-o', '--out', default='output.wav')
    ap.add_argument('--gptsovits', default=os.environ.get('GPT_SOVITS_HOME'),
                    help='GPT-SoVITS package directory (contains api.py and GPT_SoVITS/); or set GPT_SOVITS_HOME')
    ap.add_argument('--weight', default=str(REPO / 'weights' / 'raiden_clean_e4_s192.pth'))
    ap.add_argument('--preset', choices=PRESETS, default='b1')
    ap.add_argument('--s1', help='override the preset GPT checkpoint')
    ap.add_argument('--ref')
    ap.add_argument('--prompt-file')
    ap.add_argument('--seed', type=int, default=43)
    ap.add_argument('--max-chars', type=int, default=120)
    ap.add_argument('--speed', type=float, default=1.0)
    a = ap.parse_args()

    cwd = Path.cwd()
    out = Path(a.out).expanduser()
    if not out.is_absolute():
        out = (cwd / out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    home = Path(a.gptsovits).expanduser().resolve() if a.gptsovits else None
    if not home or not (home / 'api.py').is_file() or not (home / 'GPT_SoVITS').is_dir():
        raise SystemExit('--gptsovits must point to a GPT-SoVITS package directory (containing api.py and GPT_SoVITS/), or set GPT_SOVITS_HOME')
    ref_name, prompt_name, sample, noise = PRESETS[a.preset]
    if bool(a.ref) != bool(a.prompt_file):
        ap.error('--ref and --prompt-file must be set together')
    ref = Path(a.ref).resolve() if a.ref else REPO / 'reference' / ref_name
    prompt_file = Path(a.prompt_file).resolve() if a.prompt_file else REPO / 'reference' / prompt_name
    weight = Path(a.weight).resolve()
    if a.s1:
        s1 = Path(a.s1).resolve()
    elif a.preset == 'b1':
        s1 = REPO / 'weights/raiden_B_s1-e1.ckpt'
        if not s1.is_file() or s1.stat().st_size < 1024:
            raise SystemExit('B1 checkpoint missing or Git LFS pointer only. Run git lfs install and git lfs pull in the cloned repository.')
    else:
        s1 = home / 'GPT_SoVITS/pretrained_models/s1bert25hz-2kh-longer-epoch=68e-step=50232.ckpt'
    for p in (s1, weight, ref, prompt_file):
        if not p.is_file():
            raise SystemExit('missing file: %s' % p)
    prompt = prompt_file.read_text(encoding='utf-8-sig').strip()
    if not prompt:
        raise SystemExit('empty prompt text')

    raw = Path(a.text_file).read_text(encoding='utf-8-sig') if a.text_file else (a.text or '')
    raw = raw.strip()
    if not raw:
        raise SystemExit('empty text: use --text or --text-file')
    plan, gaps = build_plan(raw, a.max_chars)

    os.chdir(str(home))
    os.environ['PATH'] = os.pathsep.join([str(home / 'runtime'), str(home / 'runtime/Scripts'),
                                        str(home), os.environ.get('PATH', '')])
    sys.path[:0] = [str(home), str(home / 'GPT_SoVITS')]
    os.environ.update(version='v1', PYTHONDONTWRITEBYTECODE='1', HF_HUB_OFFLINE='1',
                      TRANSFORMERS_OFFLINE='1', MPLCONFIGDIR=str(REPO / '.mplcache'),
                      OMP_NUM_THREADS='2', MKL_NUM_THREADS='2')
    argv = sys.argv
    sys.argv = ['api.py', '-g', str(s1), '-s', str(weight), '-d', 'cuda', '-hp']
    try:
        import api
    finally:
        sys.argv = argv
    if 'default' not in api.speaker_list:
        raise SystemExit('api.py did not load the GPT/S2 models; check the GPT-SoVITS package and pretrained files')
    import torch, soundfile as sf
    if not torch.cuda.is_available():
        raise SystemExit('CUDA GPU is required')
    speaker = api.speaker_list.pop('default')
    gpt, s2 = speaker.gpt, speaker.sovits
    if s2.vq_model.version != 'v1' or s2.hps.data.sampling_rate != RATE:
        raise SystemExit('unexpected S2 weight (need GPT-SoVITS v1, 32 kHz)')
    stop_num = api.hz * gpt.max_sec
    limit = min(1499, stop_num)
    t0 = time.time()
    with torch.no_grad():
        wav16, _ = api.librosa.load(str(ref), sr=16000)
        ref_t = torch.from_numpy(wav16).cuda().half()
        ref_t = torch.cat((ref_t, ref_t.new_zeros(int(RATE * 0.3))))
        ssl = api.ssl_model.model(ref_t[None])['last_hidden_state'].transpose(1, 2)
        spec = api.get_spepc(s2.hps, str(ref)).half().cuda()
        def as_feat(t):
            if t[-1] not in api.splits:
                t += '。'
            return api.get_phones_and_bert(t, 'zh', 'v1')
        p1, b1, _ = as_feat(prompt)
        prompt_codes = s2.vq_model.extract_latent(ssl)[0, 0][None]
        def set_seed():
            random.seed(a.seed)
            np.random.seed(a.seed)
            torch.manual_seed(a.seed)
            torch.cuda.manual_seed_all(a.seed)
        set_seed()
        def synth_once(chunk_text):
            p2, b2, _ = as_feat(chunk_text)
            ids = torch.LongTensor(p1 + p2).cuda()[None]
            lens = torch.tensor([ids.shape[-1]], device='cuda')
            bert = torch.cat((b1, b2), 1)[None]
            target = torch.LongTensor(p2).cuda()[None]
            if a.preset == 'legacy':
                set_seed()
            pred, idx = gpt.t2s_model.model.infer_panel(ids, lens, prompt_codes, bert, early_stop_num=stop_num, **sample)
            if idx <= 0 or pred.shape[-1] != prompt_codes.shape[-1] + idx:
                raise RuntimeError('bad prompt/semantic boundary')
            sem = pred[:, -idx:][None]
            audio = s2.vq_model.decode(sem, target, [spec], speed=a.speed, noise_scale=noise)[0, 0].float().cpu().numpy()
            if not len(audio) or not np.isfinite(audio).all():
                raise RuntimeError('invalid audio')
            return audio, idx
        def synth(chunk_text):
            audio, idx = synth_once(chunk_text)
            if idx < limit:
                return audio
            sents = split_sentences(chunk_text)
            if len(sents) < 2:
                print('WARNING: chunk hit the length limit and has a single sentence; keeping the cut.', flush=True)
                return audio
            mid = len(sents) // 2
            left, right = ''.join(sents[:mid]), ''.join(sents[mid:])
            print('  length limit reached; splitting %d sentences -> %d + %d' % (len(sents), mid, len(sents) - mid), flush=True)
            a1, a2 = synth(left), synth(right)
            return np.concatenate([a1, np.zeros(int(RATE * 0.18), dtype=np.float32), a2])
        pieces, chunks_meta = [], []
        for i, (chunk_text, gap) in enumerate(zip(plan, gaps), 1):
            audio = synth(chunk_text)
            audio = (audio / max(1.0, float(np.abs(audio).max()))).astype(np.float32)
            pieces.append(audio)
            if gap:
                pieces.append(np.zeros(int(RATE * gap / 1000.0), dtype=np.float32))
            chunks_meta.append(dict(index=i, text=chunk_text, seconds=round(len(audio) / RATE, 3), gap_ms_after=gap))
            print('[%d/%d] %.2fs  %s' % (i, len(plan), len(audio) / RATE, chunk_text[:26]), flush=True)
        full = np.concatenate(pieces)
        full = full / max(1.0, float(np.abs(full).max()))
        sf.write(str(out), full, RATE, subtype='PCM_16', format='WAV')
        meta = dict(text=raw, weight=str(weight), weight_sha256=sha(weight), seed=a.seed,
                    reference=str(ref), ref_sha256=sha(ref), prompt_text=prompt,
                    preset=a.preset, s1=str(s1), s1_sha256=sha(s1), noise_scale=noise,
                    version='v1', sample_rate=RATE, speed=a.speed, sample=sample,
                    output_padding_ms=0, chunks=chunks_meta,
                    seconds=round(len(full) / RATE, 3), wav_sha256=sha(out),
                    note='Inter-chunk zeros are editorial pauses inserted by tts.py.')
        out.with_suffix('.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf8')
        print('saved %s  %.2fs  (%d chunks, %.1fs elapsed)' % (out, len(full) / RATE, len(plan), time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
