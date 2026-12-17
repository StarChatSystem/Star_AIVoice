# -*- coding: utf-8 -*-
"""可选：把模型生成的台词校准到原版录音的时间轴与基频曲线。

仅对 config.json 中配置了 `calibrate_ref` 的指定台词启用：
  * 模型负责音色与频谱包络（WORLD sp/ap 来自模型输出）；
  * 原版录音只作为时长/停顿与 F0 曲线的参考；
  * 用 DTW 把模型频谱帧映射到原版时间轴，再以原版 F0 重新合成。

依赖 numpy / librosa / pyworld / soundfile（GPT-SoVITS 运行时已包含）。
"""
import numpy as np

FS = 48000
FP = 5.0
HOP = 480


def _load48(path):
    import soundfile as sf
    import librosa
    y, sr = sf.read(path, dtype="float32")
    if y.ndim > 1:
        y = y.mean(axis=1)
    if sr != FS:
        y = librosa.resample(y, orig_sr=sr, target_sr=FS, res_type="kaiser_best").astype(np.float32)
    return np.ascontiguousarray(y, dtype=np.float32)


def _to_float(audio):
    a = np.asarray(audio)
    if a.ndim > 1:
        a = a.mean(axis=1)
    if np.issubdtype(a.dtype, np.integer):
        a = a.astype(np.float32) / 32768.0
    return np.ascontiguousarray(a.astype(np.float32))


def _mel_db(y):
    import librosa
    m = librosa.feature.melspectrogram(y=y.astype(np.float32), sr=FS, n_fft=2048, hop_length=HOP,
                                       n_mels=80, fmin=60, fmax=16000, power=2.0)
    return librosa.power_to_db(m, ref=np.max)


def _cmvn(db):
    return (db - db.mean(axis=1, keepdims=True)) / (db.std(axis=1, keepdims=True) + 1e-6)


def _dtw_map(xo, xg):
    """原版 mel 帧 -> 模型 mel 帧的连续映射（与评测用 DTW 特征一致，不做子序列裁剪）。"""
    import librosa
    co = _cmvn(_mel_db(xo)).astype(np.float32)
    cg = _cmvn(_mel_db(xg)).astype(np.float32)
    _, wp = librosa.sequence.dtw(X=co, Y=cg, metric="euclidean")
    wp = wp[::-1]
    n_o = co.shape[1]
    buckets = [[] for _ in range(n_o)]
    for i, j in wp:
        if 0 <= i < n_o:
            buckets[i].append(int(j))
    map_j = np.full(n_o, np.nan)
    for i, lst in enumerate(buckets):
        if lst:
            map_j[i] = float(np.mean(lst))
    idx = np.arange(n_o)
    valid = ~np.isnan(map_j)
    if not valid.any():
        raise RuntimeError("DTW 对齐失败")
    map_j = np.interp(idx, idx[valid], map_j[valid])
    return n_o, map_j


def calibrate_audio(audio, sr, ref_path, out_sr=None):
    """返回 (校准后的 float32 波形, 采样率)。

    audio: 模型输出（int16 或 float32 均可，单声道/立体声皆可）
    sr: audio 的采样率
    ref_path: 原版参考录音路径
    out_sr: 输出采样率，默认与输入 sr 相同
    """
    import librosa
    import pyworld as pw

    out_sr = int(out_sr or sr)
    gen = _to_float(audio)
    if sr != FS:
        gen48 = librosa.resample(gen, orig_sr=sr, target_sr=FS, res_type="kaiser_best").astype(np.float32)
    else:
        gen48 = gen
    ref_full = _load48(ref_path)
    if len(gen48) < FS // 10 or len(ref_full) < FS // 10:
        raise RuntimeError("音频过短，无法校准")

    # 裁掉首尾静音后再对齐（与评测口径一致）
    ref_trim, ref_idx = librosa.effects.trim(ref_full, top_db=35)
    gen_trim, _ = librosa.effects.trim(gen48, top_db=35)
    if len(ref_trim) < FS // 10 or len(gen_trim) < FS // 10:
        raise RuntimeError("有效语音过短，无法校准")
    ref_trim = np.ascontiguousarray(ref_trim, dtype=np.float64)
    gen_trim = np.ascontiguousarray(gen_trim, dtype=np.float64)

    f0o, to = pw.harvest(ref_trim, FS, f0_floor=60.0, f0_ceil=760.0, frame_period=FP)
    spo = np.nan_to_num(pw.cheaptrick(ref_trim, f0o, to, FS), nan=1e-12, posinf=1e-12, neginf=1e-12)
    f0m, tm = pw.harvest(gen_trim, FS, f0_floor=60.0, f0_ceil=760.0, frame_period=FP)
    spm = np.nan_to_num(pw.cheaptrick(gen_trim, f0m, tm, FS), nan=1e-12, posinf=1e-12, neginf=1e-12)
    apm = np.nan_to_num(pw.d4c(gen_trim, f0m, tm, FS), nan=1.0, posinf=1.0, neginf=1.0)
    if len(f0m) < 4 or len(f0o) < 4:
        raise RuntimeError("声码器分析帧数不足")

    n_o_mel, map_j = _dtw_map(ref_trim, gen_trim)
    n_frames = len(f0o)
    k = np.arange(n_frames)
    orig_mel_pos = np.clip(k * (FP / 1000.0) / (HOP / FS), 0, n_o_mel - 1)
    gen_mel_pos = np.interp(orig_mel_pos, np.arange(n_o_mel), map_j)
    gen_world_pos = np.clip(gen_mel_pos * ((HOP / FS) / (FP / 1000.0)), 0, len(f0m) - 1)
    j0 = np.floor(gen_world_pos).astype(int)
    j1 = np.minimum(j0 + 1, len(f0m) - 1)
    w = (gen_world_pos - j0)[:, None]
    sp_al = spm[j0] * (1 - w) + spm[j1] * w
    ap_al = apm[j0] * (1 - w) + apm[j1] * w
    ap_al = np.clip(ap_al, 0.001, 1.0)

    # 模型频谱包络 + 原版时长/停顿/F0 曲线
    sp_al = np.ascontiguousarray(sp_al, dtype=np.float64)
    ap_al = np.ascontiguousarray(ap_al, dtype=np.float64)
    y = pw.synthesize(f0o.astype(np.float64), sp_al, ap_al, FS, frame_period=FP)
    y = np.nan_to_num(np.asarray(y, dtype=np.float32), nan=0.0, posinf=0.0, neginf=0.0)
    peak = float(np.max(np.abs(y))) or 1.0
    if peak > 0.98:
        y = y / peak * 0.95

    # 放回原版完整时间轴（保留原版开头/结尾静音长度）
    full = np.zeros(len(ref_full), dtype=np.float32)
    start = int(ref_idx[0])
    end = min(len(full), start + len(y))
    if end > start:
        full[start:end] = y[: end - start]

    if out_sr != FS:
        full = librosa.resample(full, orig_sr=FS, target_sr=out_sr, res_type="kaiser_best").astype(np.float32)
    return full, out_sr


def calibrate_file(gen_path, ref_path, out_path, out_sr=None):
    """文件接口，方便命令行测试。"""
    import soundfile as sf
    y, sr = sf.read(gen_path, dtype="float32")
    out, sr2 = calibrate_audio(y, sr, ref_path, out_sr=out_sr)
    sf.write(out_path, out, sr2, subtype="PCM_16")
    return out_path
