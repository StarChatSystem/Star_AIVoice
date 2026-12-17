<p align="center">
  <img src="assets/logo_256.png" width="150" alt="Star_AIVoice">
</p>

<h1 align="center">Star_AIVoice</h1>

<p align="center">
  中文输入 → 自动翻译成日语 → 用《酒鬼女神的酒诡》FEMME 的音色合成语音
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.9-3776AB?logo=python&logoColor=white">
  <img alt="Platform" src="https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D4">
  <img alt="Engine" src="https://img.shields.io/badge/Engine-GPT--SoVITS%20v2Pro-8A2BE2">
  <img alt="License" src="https://img.shields.io/badge/Code%20License-MIT-green">
  <img alt="Model" src="https://img.shields.io/badge/Model-Non--Commercial-red">
</p>

---

## 简介

**Star_AIVoice** 是一个 Windows 桌面小工具：输入中文 → 点一下 → 自动翻译成日语 → 用游戏《酒鬼女神的酒诡》角色 FEMME（バーカス / ファム）的声线合成语音，并可试听、保存。

- 🎙️ 音色由 **276 条 / 27.5 分钟** 游戏原声微调，并做特殊短句加权二次微调；指定台词可配置逐句专用权重与原版参考音自动切换（GPT-SoVITS v2Pro）
- 🎯 **指定长句声调校准（v2.0）**：可选配置 `calibrate_ref`，模型生成后按原版录音校准停顿、时长与 F0 曲线，音色仍来自模型
- 🎭 **四种参考语气**可选：日常 / 战斗·技能 / 挑逗 / 醉态·撒娇，改善特殊短句的语气还原
- 🈶 中文自动翻译成日语，译文可手动修改后再合成
- 🔊 32 kHz 输出，长文本自动按句切分、句间自然停顿
- 🖥️ 纯 Tkinter 图形界面，双击即用
- 📦 支持「便携版」（自带 Python 运行时）与「轻量版」（使用已安装的 GPT-SoVITS）
- 🆓 **代码**以 MIT 开源

> ⚠️ **仅供学习交流，禁止商用。**
> 模型权重与游戏语音素材的权利归原权利人所有，**不适用 MIT**。
> 详见 [DISCLAIMER.md](DISCLAIMER.md)、[MODEL_LICENSE.md](MODEL_LICENSE.md)。

## 重要：本仓库不包含什么

为避免侵犯游戏原声版权，本仓库**不包含**：

- ❌ FEMME 模型权重（`models/*.ckpt`、`*.pth`）
- ❌ 游戏原始参考音频（`reference/*.wav`）
- ❌ 游戏本体、解包资源、Bink 音频
- ❌ 便携版运行时（约 8GB）

模型权重在独立仓库发布：

> **模型仓库：** https://github.com/StarChatSystem/Star_AIVoice-Model
>
> 仅限非商业研究使用，详见该仓库的 `MODEL_LICENSE.md`。

参考音频需要你**从自己合法持有的游戏中提取一段**，或使用你有权使用的日语人声。步骤见 [`reference/README.md`](reference/README.md)。

## 界面

![界面截图](assets/screenshot.png)

## 快速开始

### 1. 准备 GPT-SoVITS v2Pro

本工具是 GPT-SoVITS 的前端，需要一份可用的 **GPT-SoVITS v2Pro 整合包**（含 `runtime\python.exe`）。

1. 下载并解压 GPT-SoVITS v2Pro。
2. 确认目录结构类似：
   ```
   GPT-SoVITS-v2pro-20250604\
   ├── runtime\python.exe
   ├── GPT_SoVITS\
   ├── tools\
   └── config.py
   ```

### 2. 下载模型权重

从模型仓库下载：

- `FEMME-e15.ckpt`（GPT 语义模型，约 148 MB）
- `FEMME_e12_s4248.pth`（SoVITS 音色模型，约 129 MB）

放入：

```
Star_AIVoice\
└── models\
    ├── FEMME-e15.ckpt
    └── FEMME_e12_s4248.pth
```

### 3. 准备参考音频（必须，仓库不提供）

1. 从你合法持有的游戏中提取 **5–10 秒、干净、无 BGM、只有人声** 的日语片段。
2. 保存为 `reference\ref.wav`（16-bit PCM / 32 kHz 或 44.1 kHz 均可）。
3. 把这段音频的**逐字日文台词**写入 `reference\ref_text.txt`（一行即可）。
4. 参考音频决定音色和语气，越干净效果越好。

详细说明见 [`reference/README.md`](reference/README.md)。

### 4. 配置

编辑 `config.json`：

```json
{
  "gpt_sovits_root": "D:\\GPT-SoVITS\\GPT-SoVITS-v2pro-20250604",
  "gpt_model": "models\\FEMME-e15.ckpt",
  "sovits_model": "models\\FEMME_e12_s4248.pth",
  "ref_audio": "reference\\ref.wav",
  "ref_text": "reference\\ref_text.txt",
  "ref_preset": "日常"
}
```

- `gpt_sovits_root`：你的 GPT-SoVITS 根目录；便携版保持 `"env"`
- 其余路径相对于本工具目录
- 可选多语气参考：在 `ref_presets` 中按 `名称 → {audio, text}` 添加更多参考音频，`ref_preset` 为默认选中的名称

### 5. 启动

- 双击 **`启动 Star_AIVoice.vbs`**（无黑框）
- 或双击 **`Star_AIVoice.bat`**（有日志，排错用）
- 或命令行：

```bat
runtime\python.exe Star_AIVoice.py
```

> 首次合成需加载模型，约 20–40 秒；之后每句几秒。

## 使用方法

1. 在「中文原文」输入任意中文。
2. 点 **① 翻译成日语**，译文出现在下方，可手动润色。
3. 点 **② 生成 FEMME 语音**，完成后自动播放。
4. 音频保存在 `output\`，历史列表双击可重播。

在按钮栏右侧的「参考语气」下拉框可选择：**日常 / 战斗·技能 / 挑逗 / 醉态·撒娇**。
战斗、技能名等短句推荐选「战斗/技能」，醉态台词推荐选「醉态/撒娇」；默认「日常」适合普通对白。
（本仓库不包含这些参考音频；需自行准备并加入 `config.json` 的 `ref_presets`。）

也可以跳过翻译：直接在日语框输入日语，点②合成。

**指定台词（可选）**：`config.json` 的 `special_cases` 可为特定台词配置专用 GPT/SoVITS 权重、参考音、采样参数和 `calibrate_ref` 校准用原版录音。本仓库不附带这些专用文件，缺失时会自动回退默认模型；成品包 v2.0 中已启用两条指定台词：

- 「ファムファムファムファム」（中文输入「法姆法姆法姆法姆」自动翻译后同样生效）：逐句微调权重 + 原句参考音。
- 「わかった。それじゃあ、ふたりでたくさん背徳的なこと、しようね……」（`match_groups` 可容忍「二人」「わかりました」「不道徳」等写法）：默认权重生成后校准时长与 F0 曲线。

其他台词不受影响，仍走默认 FEMME 权重。

## 目录结构

```
Star_AIVoice/
├── Star_AIVoice.py          # 主程序（GUI + 翻译 + TTS 调度）
├── prosody_calibrate.py     # 指定台词的时长/基频校准（WORLD + DTW）
├── Star_AIVoice.bat         # 可见控制台的启动脚本（排错用）
├── 启动 Star_AIVoice.vbs    # 无黑框启动
├── config.json              # 路径与翻译配置
├── assets/                  # 图标与界面用图
├── models/                  # 放模型权重（需自行下载）
├── reference/               # 放参考音频与参考文本（需自行准备）
├── output/                  # 合成结果
├── LICENSE                  # MIT（仅覆盖代码）
├── MODEL_LICENSE.md         # 模型权重单独协议
├── MODEL_CARD.md            # 模型卡
├── DISCLAIMER.md            # 免责声明
└── README.md
```

## 配置说明（config.json）

| 字段 | 说明 |
|---|---|
| `gpt_sovits_root` | GPT-SoVITS 根目录。便携版为 `"env"`；轻量版填自己的安装路径 |
| `gpt_model` | 语义模型（GPT）路径，默认 `models\FEMME-e15.ckpt` |
| `sovits_model` | 音色模型（SoVITS）路径，默认 `models\FEMME_e12_s4248.pth` |
| `ref_audio` / `ref_text` | 默认参考音频与逐字台词，决定音色与语气 |
| `ref_preset` | 界面默认选中的参考语气名称，默认 `"日常"` |
| `ref_presets` | 多语气参考预设表（名称 → `audio` / `text` 路径） |
| `special_cases` | 可选，指定台词专用配置（台词 → 专用模型、参考音、`temperature` / `top_p` / `top_k`；可选 `text` 规范文本、`match_groups` 关键词组、`calibrate_ref` 校准用原版录音）；文件缺失自动回退默认模型 |
| `output_dir` | 输出目录 |
| `translate_api` | 翻译接口，默认 Google 翻译 |
| `translate_providers` | 翻译提供方顺序，默认 `["google", "mymemory"]` |
| `translation_replace` | 翻译后替换词表，例如把「親愛なる」换成「ダーリン」 |

## 常见问题

| 现象 | 原因 / 解决 |
|---|---|
| 双击没反应 / 闪退 | 用 `Star_AIVoice.bat` 启动看报错；多半是 `gpt_sovits_root` 不对 |
| `找不到 GPT-SoVITS 目录` | 修改 `config.json` 的 `gpt_sovits_root` |
| `缺少参考文本` | 在 `reference\ref_text.txt` 写入与参考音频一致的日文台词 |
| 合成是静音 | 请勿开启 FP16。本工具已强制 fp32（4GB 显存显卡 fp16 会 NaN） |
| 翻译失败 | 需要联网访问 Google；断网时直接在日语框手填 |
| 首次合成很慢 | 正在加载 GPT/SoVITS 权重，属正常 |
| 显存不足 | 关闭游戏/浏览器视频等占用显存的程序；4GB 显存即可运行 |
| 日语翻译生硬 | 机翻直译，建议在日语框微调成更自然的台词 |

## 技术细节

| 项 | 值 |
|---|---|
| 底座 | GPT-SoVITS v2Pro |
| 训练数据 | 276 条 / 27.5 分钟（BAR_TALK 198 + BAR_F 32 + BATTLE_F 46）；二次微调加权至 354 条（78 条特殊短句重复一次） |
| 转写 | faster-whisper large-v3-turbo（日语） |
| SoVITS | 共 12 epochs（v1 8 epochs + 二次微调 4 epochs），batch=1 |
| GPT | 共 15 epochs（v1 10 epochs + 二次微调 5 epochs），top-3 准确率约 99.3–99.5% |
| 推理 | fp32，32 kHz；中文/英文可用但带日语口音 |
| 参考语气 | 4 套参考音（日常 / 战斗·技能 / 挑逗 / 醉态·撒娇），按台词类型切换 |
| 逐句专项（可选） | 「ファムファムファムファム」：目标句 GPT 15 epochs + SoVITS 8 epochs，仅对该句启用；实测时长 1.95–1.97 秒（原版约 1.98 秒），F0 曲线中位误差约 0.3–0.4 半音，F0 相关约 0.88–0.96，频谱相关约 0.87–0.90 |
| 长句校准（可选，v2.0） | 「わかった。それじゃあ、ふたりでたくさん背徳的なこと、しようね……」：模型生成后以原版录音校准时长、停顿与 F0 曲线；实测有效语音 8.60–8.61 秒（原版 8.62 秒），F0 曲线中位误差约 0.07–0.09 半音，F0 相关约 0.83–0.94，频谱相关约 0.83–0.87；模型原始输出对应为 2.36 半音 / 0.52 / 0.78 |
| 听写相似度 | 日语样音 93–97% |

## 开源协议

- **代码**：MIT License，详见 [LICENSE](LICENSE)。
- **模型权重**：不适用 MIT，采用 `FEMME Voice Model License 1.0（Non-Commercial, Research-Only）`，详见 [MODEL_LICENSE.md](MODEL_LICENSE.md)。
- **游戏素材 / 角色 / 语音**：版权归原权利人所有；本仓库不包含游戏原声。
- **第三方组件**：GPT-SoVITS（MIT）、PyTorch（BSD-3-Clause）、Python（PSF）等，版权归各自作者。

## 免责声明

使用本项目即表示您已阅读并同意 [DISCLAIMER.md](DISCLAIMER.md)：

- 仅供个人学习、研究、交流，**禁止商业用途**；
- 不得用于冒充真人、诈骗、骚扰、诽谤或任何违法用途；
- AI 合成内容请主动标注；
- 因使用本项目产生的一切后果由使用者自行承担；
- 若权利人认为内容侵权，请联系删除。

## 致谢

- [GPT-SoVITS](https://github.com/RVC-Boss/GPT-SoVITS) — 语音克隆与合成框架
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) — 数据集转写
- [vgmstream](https://github.com/vgmstream/vgmstream) — Bink Audio 解码
- 游戏《酒鬼女神的酒诡》原制作组 — 原始语音素材

---

<p align="center"><sub>Star_AIVoice · 用爱发电，请勿商用</sub></p>
