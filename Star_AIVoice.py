# -*- coding: utf-8 -*-
"""
Star_AIVoice
输入中文 -> 自动翻译成日语 -> 用《酒鬼女神的酒诡》FEMME 音色合成语音

仅供学习、研究与个人使用，禁止任何商业用途。
详见同目录 LICENSE 与 DISCLAIMER.md。
"""
import os
import sys
import json
import time
import html
import queue
import threading
import urllib.parse
import urllib.request
import tkinter as tk
from tkinter import ttk, messagebox

APP_NAME = "Star_AIVoice"
VERSION = "2.0.0"

TOOL_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(TOOL_DIR, "config.json")
ASSETS_DIR = os.path.join(TOOL_DIR, "assets")
ICON_PATH = os.path.join(ASSETS_DIR, "star_aivoice.ico")
LOGO_PATH = os.path.join(ASSETS_DIR, "logo_64.png")

DEFAULT_CONFIG = {
    "gpt_sovits_root": r"env",
    "gpt_model": r"models\FEMME-e15.ckpt",
    "sovits_model": r"models\FEMME_e12_s4248.pth",
    "ref_audio": r"reference\BAR_TALK_PHASE020_040_000.wav",
    "ref_text": r"reference\ref_text.txt",
    "ref_preset": "日常",
    "ref_presets": {
        "日常": {
            "audio": r"reference\BAR_TALK_PHASE020_040_000.wav",
            "text": r"reference\ref_text.txt",
        },
        "战斗/技能": {
            "audio": r"reference\presets\battle.wav",
            "text": r"reference\presets\battle.txt",
        },
        "挑逗": {
            "audio": r"reference\presets\tease.wav",
            "text": r"reference\presets\tease.txt",
        },
        "醉态/撒娇": {
            "audio": r"reference\presets\drunk.wav",
            "text": r"reference\presets\drunk.txt",
        },
    },
    # 指定台词专用：使用针对该句微调的权重和原句参考音，不影响其他台词
    "special_cases": {
        "ファムファムファムファム": {
            "gpt_model": r"models\FEMME4-e15.ckpt",
            "sovits_model": r"models\FEMME4_e8_s960.pth",
            "ref_audio": r"reference\presets\chant_selfref.wav",
            "ref_text": r"reference\presets\chant_selfref.txt",
            "temperature": 0.4,
            "top_p": 0.6,
            "top_k": 15,
        },
        "わかった。それじゃあ、ふたりでたくさん背徳的なこと、しようね……": {
            "text": "わかった。それじゃあ、ふたりでたくさん背徳的なこと、しようね……",
            "match_groups": [
                ["わかった", "わかりました"],
                ["それじゃあ", "それでは", "じゃあ"],
                ["背徳", "不道徳"],
                ["しよう", "しましょう"],
            ],
            "gpt_model": r"models\FEMME-e15.ckpt",
            "sovits_model": r"models\FEMME_e12_s4248.pth",
            "ref_audio": r"reference\presets\backtoku_orig.wav",
            "ref_text": r"reference\presets\backtoku_ref.txt",
            "calibrate_ref": r"reference\presets\backtoku_orig.wav",
            "temperature": 0.8,
            "top_p": 0.9,
            "top_k": 20,
        },
    },
    "output_dir": r"output",
    "translate_api": "https://translate.googleapis.com/translate_a/single",
    "translate_providers": ["google", "mymemory"],
    "translation_replace": [
        ["親愛なる", "ダーリン"],
        ["親愛な", "ダーリン"],
        ["ダーリンちゃん", "ダーリン"],
    ],
}


def _abs(path):
    if path and not os.path.isabs(path):
        return os.path.normpath(os.path.join(TOOL_DIR, path))
    return path


_CASE_PUNCT = " \t\r\n　。、，,.．！？!?；;：:…・「」『』"


def _norm_case_key(text):
    return "".join(ch for ch in str(text or "") if ch not in _CASE_PUNCT)


def load_config():
    cfg = dict(DEFAULT_CONFIG)
    if os.path.exists(CONFIG_PATH):
        try:
            cfg.update(json.load(open(CONFIG_PATH, encoding="utf-8-sig")))
        except Exception:
            pass
    for k in ("gpt_sovits_root", "gpt_model", "sovits_model",
              "ref_audio", "ref_text", "output_dir"):
        cfg[k] = _abs(cfg.get(k, ""))
    presets = cfg.get("ref_presets")
    if isinstance(presets, dict):
        norm = {}
        for name, item in presets.items():
            if not isinstance(item, dict):
                continue
            audio = _abs(item.get("audio", ""))
            text = _abs(item.get("text", ""))
            if audio or text:
                norm[str(name)] = {"audio": audio, "text": text}
        cfg["ref_presets"] = norm
    cases = cfg.get("special_cases")
    if isinstance(cases, dict):
        norm_cases = {}
        for name, item in cases.items():
            if not isinstance(item, dict):
                continue
            entry = {}
            for k in ("gpt_model", "sovits_model", "ref_audio", "ref_text", "calibrate_ref"):
                if item.get(k):
                    entry[k] = _abs(item[k])
            for k in ("temperature", "top_p", "top_k"):
                if item.get(k) is not None:
                    entry[k] = item[k]
            if item.get("text"):
                entry["text"] = str(item["text"])
            if isinstance(item.get("match_groups"), list):
                groups = [[str(x) for x in g if str(x)] for g in item["match_groups"] if isinstance(g, list)]
                if groups and all(groups):
                    entry["match_groups"] = groups
            if entry:
                norm_cases[_norm_case_key(name)] = entry
        cfg["special_cases"] = norm_cases
    else:
        cfg["special_cases"] = {}
    # 便携版：env 目录自带 GPT-SoVITS 时不依赖外部安装
    env_dir = os.path.join(TOOL_DIR, "env")
    if os.path.isdir(os.path.join(env_dir, "runtime")):
        if not os.path.isdir(os.path.join(cfg["gpt_sovits_root"], "runtime")):
            cfg["gpt_sovits_root"] = env_dir
    return cfg


CFG = load_config()
os.environ["version"] = "v2Pro"
os.environ.setdefault("is_half", "False")   # fp16 在 4GB 卡上会输出静音

_tts_state = {"ready": False, "error": None}


# ---------------- 翻译 ----------------
TRANSLATE_APIS = [
    "https://translate.googleapis.com/translate_a/single",
    "https://clients5.google.com/translate_a/single",
]


def _apply_fixes(text):
    """把直译里不像 FEMME 口吻的词换掉。"""
    fixes = CFG.get("translation_replace") or DEFAULT_CONFIG["translation_replace"]
    for a, b in fixes:
        text = text.replace(a, b)
    return text


def _parse_translate(data):
    # dj=1 格式: {"sentences": [{"trans": "..."}]}
    if isinstance(data, dict) and "sentences" in data:
        return "".join(s.get("trans", "") for s in data["sentences"]).strip()
    # 传统格式: [[["译文","原文",...], ...], ...]
    parts = []
    for seg in data[0]:
        if seg and seg[0]:
            parts.append(seg[0])
    return "".join(parts).strip()


def _http_json(url, headers=None, data=None, timeout=15):
    req = urllib.request.Request(
        url, data=data, headers=headers or {},
        method="POST" if data is not None else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read().decode("utf-8", errors="replace")
    return json.loads(raw)


def _google_once(text, api):
    q = urllib.parse.urlencode({
        "client": "gtx", "sl": "zh-CN", "tl": "ja",
        "dt": "t", "dj": "1", "q": text,
    })
    data = _http_json(api + "?" + q, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/120.0 Safari/537.36",
        "Accept": "application/json,text/plain,*/*",
    }, timeout=12)
    return _parse_translate(data)


def _translate_google(text):
    apis = list(TRANSLATE_APIS)
    if CFG.get("translate_api"):
        apis.insert(0, CFG["translate_api"])
    last_err = None
    for attempt in range(2):
        for api in apis:
            try:
                out = _google_once(text, api)
                if out:
                    return out
            except Exception as e:  # noqa: BLE001
                last_err = e
        time.sleep(0.8 * (attempt + 1))
    raise RuntimeError(str(last_err or "google empty"))


def _translate_mymemory(text):
    """MyMemory 免费接口，作为 Google 被墙/超时时的备用。"""
    out = []
    for chunk in _chunk_text(text, 400):
        q = urllib.parse.urlencode({"q": chunk, "langpair": "zh-CN|ja"})
        data = _http_json(
            "https://api.mymemory.translated.net/get?" + q,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
            timeout=15)
        seg = (data.get("responseData") or {}).get("translatedText") or ""
        seg = html.unescape(seg).strip()
        if not seg:
            raise RuntimeError("mymemory empty: %s" % str(data)[:120])
        out.append(seg)
    return "".join(out)


def translate_zh_to_ja(text, retries=2):
    text = text.strip()
    if not text:
        return ""
    providers = CFG.get("translate_providers") or ["google", "mymemory"]
    errors = []
    for name in providers or ["google", "mymemory"]:
        try:
            if name == "mymemory":
                out = _translate_mymemory(text)
            else:
                out = _translate_google(text)
            if out:
                return _apply_fixes(out)
        except Exception as e:  # noqa: BLE001
            errors.append("%s: %s" % (name, e))
    raise RuntimeError("翻译接口均不可用（%s），可直接在日语框手填" % "; ".join(errors)[:160])


def _chunk_text(text, limit=400):
    """按句切分，确保每段不超过 limit（MyMemory 限制）。"""
    parts, buf = [], ""
    for ch in text:
        buf += ch
        if ch in "。！？!?；;\n" and len(buf) >= 20:
            parts.append(buf)
            buf = ""
    if buf:
        parts.append(buf)
    out = []
    for p in parts:
        while len(p) > limit:
            out.append(p[:limit])
            p = p[limit:]
        if p:
            out.append(p)
    return out


# ---------------- TTS ----------------
def _init_tts():
    if _tts_state["ready"]:
        return
    root = CFG["gpt_sovits_root"]
    if not os.path.isdir(root):
        raise RuntimeError("找不到 GPT-SoVITS 目录: %s" % root)
    os.chdir(root)
    # 便携版 runtime 的 users.pth 可能指向别的机器，这里显式补齐搜索路径
    for p in (root, os.path.join(root, "GPT_SoVITS"),
              os.path.join(root, "tools"),
              os.path.join(root, "GPT_SoVITS", "BigVGAN")):
        if os.path.isdir(p) and p not in sys.path:
            sys.path.insert(0, p)
    import torch  # noqa
    from tools.i18n.i18n import I18nAuto
    # 让 inference_webui 在 import 时直接加载我们的权重，避免它去找空目录里的默认模型
    os.environ["gpt_path"] = CFG["gpt_model"]
    os.environ["sovits_path"] = CFG["sovits_model"]
    from GPT_SoVITS.inference_webui import (  # noqa
        get_tts_wav, change_gpt_weights, change_sovits_weights,
    )
    for p in (CFG["gpt_model"], CFG["sovits_model"], CFG["ref_audio"]):
        if not os.path.exists(p):
            raise RuntimeError("缺失文件: %s" % p)
    if not os.path.exists(CFG["ref_text"]):
        raise RuntimeError(
            "缺少参考文本: %s\n请把与参考音频一致的日文台词写入该文件。" % CFG["ref_text"])
    _tts_state["i18n"] = I18nAuto()
    _tts_state["get_tts_wav"] = get_tts_wav
    _tts_state["change_gpt_weights"] = change_gpt_weights
    _tts_state["change_sovits_weights"] = change_sovits_weights
    _tts_state["active_gpt"] = os.path.normcase(os.path.abspath(CFG["gpt_model"]))
    _tts_state["active_sovits"] = os.path.normcase(os.path.abspath(CFG["sovits_model"]))
    _tts_state["ready"] = True


def _split_sentences(text, limit=60):
    marks = "。！？!?；;"
    out, buf = [], ""
    for ch in text:
        if ch == "\n":
            if buf.strip():
                out.append(buf.strip())
            buf = ""
            continue
        buf += ch
        if ch in marks:
            if buf.strip():
                out.append(buf.strip())
            buf = ""
    if buf.strip():
        out.append(buf.strip())
    # 超长句再切
    result = []
    for s in out:
        while len(s) > limit:
            cut = max(s.rfind("、", 0, limit), s.rfind("，", 0, limit), limit - 10)
            if cut <= 0:
                cut = limit
            result.append(s[:cut].strip())
            s = s[cut:].strip()
        if s:
            result.append(s)
    return result or [text.strip()]


def _resolve_reference(preset=None):
    """返回 (参考音频路径, 参考文本路径)。preset 为空时用 config 的 ref_preset 或 ref_audio。"""
    presets = CFG.get("ref_presets") or {}
    name = preset or CFG.get("ref_preset") or ""
    item = presets.get(name)
    if isinstance(item, dict) and (item.get("audio") or item.get("text")):
        return _abs(item.get("audio", "")), _abs(item.get("text", ""))
    return _abs(CFG.get("ref_audio", "")), _abs(CFG.get("ref_text", ""))


def _case_files_ok(case):
    # 特殊权重/参考音未随包提供时自动回退到默认模型
    for k in ("gpt_model", "sovits_model", "ref_audio", "ref_text"):
        p = case.get(k)
        if p and not os.path.exists(p):
            return False
    return True


def _find_special_case(text):
    cases = CFG.get("special_cases") or {}
    key = _norm_case_key(text)
    if not key:
        return None
    case = cases.get(key)
    if case:
        return case if _case_files_ok(case) else None
    # 没有精确命中时，按关键词组匹配（容忍标点、送假名与机翻近义词差异）
    for item in cases.values():
        groups = item.get("match_groups")
        if not groups:
            continue
        if all(any(tok in key for tok in grp) for grp in groups):
            return item if _case_files_ok(item) else None
    return None


def _ensure_weights(gpt_model, sovits_model):
    """按需切换 GPT / SoVITS 权重；路径没变时不重复加载。"""
    _init_tts()
    g = os.path.normcase(os.path.abspath(gpt_model))
    s = os.path.normcase(os.path.abspath(sovits_model))
    for label, p in (("GPT 模型", gpt_model), ("SoVITS 模型", sovits_model)):
        if not os.path.exists(p):
            raise RuntimeError("缺失%s: %s" % (label, p))
    ja = _tts_state["i18n"]("日文")
    if _tts_state.get("active_gpt") != g:
        _tts_state["change_gpt_weights"](gpt_model)
        _tts_state["active_gpt"] = g
    if _tts_state.get("active_sovits") != s:
        # change_sovits_weights 是生成器，必须迭代到底才会完成加载
        for _ in _tts_state["change_sovits_weights"](sovits_model, ja, ja):
            pass
        _tts_state["active_sovits"] = s


def synthesize(ja_text, out_path=None, preset=None):
    _init_tts()
    import numpy as np
    import soundfile as sf
    gen_fn = _tts_state["get_tts_wav"]
    ref_audio, ref_text_path = _resolve_reference(preset)
    if out_path is None:
        outdir = CFG["output_dir"]
        os.makedirs(outdir, exist_ok=True)
        out_path = os.path.join(outdir, time.strftime("star_voice_%Y%m%d_%H%M%S.wav"))

    pieces = []
    sr_out = 32000
    # 整段文本直接命中特殊台词时不再按句号拆分（例如长句中间有「。」）
    whole_case = _find_special_case(ja_text)
    if whole_case:
        sentences = [whole_case.get("text") or ja_text.strip()]
    else:
        sentences = _split_sentences(ja_text)
    for i, sent in enumerate(sentences):
        case = whole_case if (whole_case and len(sentences) == 1) else _find_special_case(sent)
        top_p, temperature, top_k = 1.0, 1.0, 20
        calibrate_ref = None
        if case:
            gpt_model = case.get("gpt_model") or CFG["gpt_model"]
            sovits_model = case.get("sovits_model") or CFG["sovits_model"]
            s_ref_audio = case.get("ref_audio") or ref_audio
            s_ref_text = case.get("ref_text") or ref_text_path
            top_p = float(case.get("top_p", top_p))
            temperature = float(case.get("temperature", temperature))
            top_k = int(case.get("top_k", top_k))
            calibrate_ref = case.get("calibrate_ref")
        else:
            gpt_model = CFG["gpt_model"]
            sovits_model = CFG["sovits_model"]
            s_ref_audio, s_ref_text = ref_audio, ref_text_path
        for label, p in (("参考音频", s_ref_audio), ("参考文本", s_ref_text)):
            if not p or not os.path.exists(p):
                raise RuntimeError("缺少%s: %s（请在 config.json 的 ref_presets / ref_audio 中配置）" % (label, p or "(空)"))
        _ensure_weights(gpt_model, sovits_model)
        prompt_text = open(s_ref_text, encoding="utf-8-sig").read().strip()
        i18n = _tts_state["i18n"]
        ja = i18n("日文")
        last = None
        for sr, audio in gen_fn(
            ref_wav_path=s_ref_audio,
            prompt_text=prompt_text,
            prompt_language=ja,
            text=sent,
            text_language=ja,
            top_k=top_k,
            top_p=top_p,
            temperature=temperature,
        ):
            last = (sr, audio)
        if last is None:
            continue
        sr_out, audio = last
        a = np.asarray(audio, dtype=np.int16)
        # 指定台词可选：把模型输出校准到原版录音的时长与声调曲线（音色仍来自模型）
        if calibrate_ref and os.path.exists(calibrate_ref):
            try:
                from prosody_calibrate import calibrate_audio
                cal, sr_cal = calibrate_audio(a, sr_out, calibrate_ref, out_sr=sr_out)
                a = np.clip(cal * 32767.0, -32768, 32767).astype(np.int16)
                sr_out = sr_cal
            except Exception:
                pass  # 校准失败时退回模型原始输出
        pieces.append(a)
        # 句间停顿；最后一句后不再追加，避免成品尾部多出 0.18 秒静音
        if i + 1 < len(sentences):
            pieces.append(np.zeros(int(sr_out * 0.18), dtype=np.int16))
    if not pieces:
        raise RuntimeError("合成失败：没有产出音频")
    full = np.concatenate(pieces)
    sf.write(out_path, full, sr_out)
    return out_path


# ---------------- GUI ----------------
class App:
    def __init__(self, root):
        self.root = root
        root.title("%s v%s · FEMME 中文语音合成" % (APP_NAME, VERSION))
        root.geometry("860x720")
        root.minsize(740, 620)
        self._set_icon()
        self.q = queue.Queue()
        self.last_wav = None
        self.busy = False

        self._build()
        self._poll()

    def _set_icon(self):
        try:
            if os.path.exists(ICON_PATH):
                self.root.iconbitmap(default=ICON_PATH)
        except Exception:
            pass

    def _build(self):
        pad = {"padx": 12, "pady": 6}
        main = ttk.Frame(self.root)
        main.pack(fill="both", expand=True)

        # 顶栏：Logo + 标题 + 关于
        head = ttk.Frame(main)
        head.pack(fill="x", padx=12, pady=(10, 2))
        self._logo_img = None
        if os.path.exists(LOGO_PATH):
            try:
                self._logo_img = tk.PhotoImage(file=LOGO_PATH)
                ttk.Label(head, image=self._logo_img).pack(side="left")
            except Exception:
                self._logo_img = None
        tbox = ttk.Frame(head)
        tbox.pack(side="left", padx=10)
        ttk.Label(tbox, text="%s  v%s" % (APP_NAME, VERSION),
                  font=("Microsoft YaHei UI", 17, "bold")).pack(anchor="w")
        ttk.Label(tbox, text="中文 → 日文 → FEMME 语音",
                  font=("Microsoft YaHei UI", 10), foreground="#666").pack(anchor="w")
        ttk.Button(head, text="关于 / 免责声明", command=self.show_about).pack(side="right")

        ttk.Separator(main, orient="horizontal").pack(fill="x", padx=12, pady=(4, 0))

        ttk.Label(main, text="中文原文", font=("Microsoft YaHei UI", 11, "bold")).pack(anchor="w", **pad)
        self.txt_zh = tk.Text(main, height=7, wrap="word", font=("Microsoft YaHei UI", 11),
                              undo=True, relief="solid", bd=1)
        self.txt_zh.pack(fill="x", padx=12)
        self.txt_zh.insert("1.0", "亲爱的，今晚也一起喝酒吧，我会好好招待你的。")

        bar = ttk.Frame(main)
        bar.pack(fill="x", **pad)
        tt = ttk.Frame(bar)
        tt.pack(side="right")
        _presets = list((CFG.get("ref_presets") or {}).keys())
        _def_preset = CFG.get("ref_preset") if CFG.get("ref_preset") in _presets else (_presets[0] if _presets else "")
        ttk.Label(tt, text="参考语气:", foreground="#555").pack(side="left")
        self.var_preset = tk.StringVar(value=_def_preset)
        self.cmb_preset = ttk.Combobox(tt, textvariable=self.var_preset, values=_presets,
                                       state="readonly", width=10)
        self.cmb_preset.pack(side="left", padx=(4, 0))
        self.btn_trans = ttk.Button(bar, text="① 翻译成日语", command=self.do_translate)
        self.btn_trans.pack(side="left")
        self.btn_synth = ttk.Button(bar, text="② 生成 FEMME 语音", command=self.do_synth)
        self.btn_synth.pack(side="left", padx=8)
        self.btn_play = ttk.Button(bar, text="▶ 播放", command=self.do_play, state="disabled")
        self.btn_play.pack(side="left")
        self.btn_open = ttk.Button(bar, text="打开输出文件夹", command=self.open_outdir)
        self.btn_open.pack(side="left", padx=8)

        ttk.Label(main, text="日语（自动翻译，可手动修改）", font=("Microsoft YaHei UI", 11, "bold")).pack(anchor="w", **pad)
        self.txt_ja = tk.Text(main, height=7, wrap="word", font=("Yu Gothic UI", 11),
                              undo=True, relief="solid", bd=1)
        self.txt_ja.pack(fill="x", padx=12)

        self.status = tk.StringVar(value="就绪")
        ttk.Label(main, textvariable=self.status, foreground="#555").pack(anchor="w", padx=14, pady=(6, 0))

        ttk.Label(main, text="生成记录（双击播放）", font=("Microsoft YaHei UI", 10)).pack(anchor="w", **pad)
        self.listbox = tk.Listbox(main, height=7, font=("Consolas", 9), relief="solid", bd=1)
        self.listbox.pack(fill="both", expand=True, padx=12)
        self.listbox.bind("<Double-Button-1>", self.play_selected)
        self._refresh_history()

        ttk.Label(main, text="仅供学习交流，禁止商用 · 游戏语音素材版权归原作者所有 · 详见 DISCLAIMER.md",
                  font=("Microsoft YaHei UI", 9), foreground="#8a6d3b").pack(anchor="w", padx=14, pady=(4, 8))

    # ---------- 线程任务 ----------
    def _run(self, fn, on_ok, on_err, start_msg):
        if self.busy:
            return
        self.busy = True
        self.set_status(start_msg)
        self._toggle_buttons(False)

        def work():
            try:
                res = fn()
                self.q.put((on_ok, res, None))
            except Exception as e:
                self.q.put((on_err, None, e))

        threading.Thread(target=work, daemon=True).start()

    def _poll(self):
        try:
            while True:
                cb, res, err = self.q.get_nowait()
                self.busy = False
                self._toggle_buttons(True)
                try:
                    if err is not None:
                        raise err
                    cb(res)
                except Exception as e:
                    self.set_status("出错了: %s" % e)
                    messagebox.showerror("错误", str(e))
        except queue.Empty:
            pass
        self.root.after(120, self._poll)

    def _toggle_buttons(self, enabled):
        st = "normal" if enabled else "disabled"
        self.btn_trans.config(state=st)
        self.btn_synth.config(state=st)
        if self.last_wav and enabled:
            self.btn_play.config(state="normal")

    def set_status(self, s):
        self.status.set(s)

    # ---------- 动作 ----------
    def show_about(self):
        text = (
            "%s v%s\n\n"
            "用途：将输入的中文翻译成日语，并用《酒鬼女神的酒诡》角色 FEMME 的音色合成语音。\n"
            "参考语气：界面右上角可切换「日常 / 战斗·技能 / 挑逗 / 醉态·撒娇」四种参考语气，改善特殊短句的语气还原。\n"
            "指定台词：部分台词会自动切换专用模型与参考音，个别长句还会以原版录音校准时长与声调。\n\n"
            "免责声明\n"
            "1. 本项目仅供个人学习、研究与技术交流，禁止任何形式的商业用途。\n"
            "2. 语音模型基于游戏内音频微调，游戏角色、语音、美术等素材版权归原游戏开发商/发行商所有。\n"
            "3. 本项目与原游戏公司无任何关联，也未获得其授权或认可。\n"
            "4. 请勿将生成的语音用于冒充真人、诈骗、诽谤、色情、政治等违法违规用途。\n"
            "5. 使用本工具产生的一切后果由使用者自行承担。\n\n"
            "开源协议：MIT（详见 LICENSE）。\n"
            "如权利人认为本项目侵权，请联系删除。"
        ) % (APP_NAME, VERSION)
        messagebox.showinfo("关于 %s · 免责声明" % APP_NAME, text)

    def do_translate(self):
        text = self.txt_zh.get("1.0", "end").strip()
        if not text:
            return
        self._run(lambda: translate_zh_to_ja(text), self._on_translated,
                  lambda e: self.set_status("翻译失败: %s（可直接在日语框手填）" % e),
                  "正在翻译…")

    def _on_translated(self, ja):
        self.txt_ja.delete("1.0", "end")
        self.txt_ja.insert("1.0", ja)
        self.set_status("翻译完成，可修改后合成")

    def do_synth(self):
        ja = self.txt_ja.get("1.0", "end").strip()
        if not ja:
            # 未翻译则自动翻译后再合成
            self.set_status("日语为空，正在先翻译…")
            text = self.txt_zh.get("1.0", "end").strip()
            if not text:
                return

            def job():
                return translate_zh_to_ja(text)

            def ok(ja2):
                self.txt_ja.delete("1.0", "end")
                self.txt_ja.insert("1.0", ja2)
                self.do_synth()
            self._run(job, ok, lambda e: self.set_status("翻译失败: %s" % e), "正在翻译…")
            return

        preset = self.var_preset.get() if hasattr(self, "var_preset") else None
        self._run(lambda: synthesize(ja, preset=preset or None), self._on_synth_done,
                  lambda e: self.set_status("合成失败: %s" % e),
                  "正在合成…（首次需加载模型，约 20-40 秒）")

    def _on_synth_done(self, path):
        self.last_wav = path
        self.btn_play.config(state="normal")
        self.set_status("已生成: %s" % os.path.basename(path))
        self._refresh_history()
        self.do_play()

    def do_play(self):
        if self.last_wav and os.path.exists(self.last_wav):
            self._play_file(self.last_wav)

    def _play_file(self, path):
        try:
            import winsound
            winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
            self.set_status("播放中: %s" % os.path.basename(path))
        except Exception as e:
            messagebox.showerror("播放失败", str(e))

    def play_selected(self, _evt=None):
        sel = self.listbox.curselection()
        if not sel:
            return
        name = self.listbox.get(sel[0])
        path = os.path.join(CFG["output_dir"], name)
        if os.path.exists(path):
            self.last_wav = path
            self._play_file(path)

    def _refresh_history(self):
        self.listbox.delete(0, "end")
        d = CFG["output_dir"]
        if not os.path.isdir(d):
            return
        files = sorted([f for f in os.listdir(d) if f.lower().endswith(".wav")], reverse=True)
        for f in files[:50]:
            self.listbox.insert("end", f)

    def open_outdir(self):
        os.makedirs(CFG["output_dir"], exist_ok=True)
        os.startfile(CFG["output_dir"])


def selftest(text):
    print("中文:", text)
    ja = translate_zh_to_ja(text)
    print("日语:", ja)
    out = synthesize(ja)
    print("输出:", out)
    import wave
    w = wave.open(out)
    print("时长: %.2f 秒" % (w.getnframes() / w.getframerate()))
    w.close()


def translate_main(text):
    ja = translate_zh_to_ja(text)
    print("日语:", ja)


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--selftest":
        selftest(sys.argv[2])
        return
    if len(sys.argv) >= 3 and sys.argv[1] == "--translate-only":
        translate_main(sys.argv[2])
        return
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
