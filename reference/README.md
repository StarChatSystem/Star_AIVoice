# 参考音频说明

GPT-SoVITS 推理需要一段 **参考音频 + 对应逐字文本**，用来确定音色和语气。

> 本仓库**不包含**游戏原始语音。请使用你自己合法持有的游戏副本中提取的片段，或你有权使用的日语人声。

## 多语气预设（v1.1）

`config.json` 的 `ref_presets` 定义了四套参考语气，界面右上角「参考语气」下拉框可直接切换：

| 名称 | 音频 | 文本 | 适用场景 |
|---|---|---|---|
| 日常 | `reference/BAR_TALK_PHASE020_040_000.wav` | `reference/ref_text.txt` | 普通对白（默认） |
| 战斗/技能 | `reference/presets/battle.wav` | `reference/presets/battle.txt` | 战斗、技能名、短促高音台词 |
| 挑逗 | `reference/presets/tease.wav` | `reference/presets/tease.txt` | 挑衅、调戏语气 |
| 醉态/撒娇 | `reference/presets/drunk.wav` | `reference/presets/drunk.txt` | 醉态、撒娇台词 |

此外，`special_cases` 中的指定台词「ファムファムファムファム」使用 `reference/presets/chant_selfref.wav` 与 `chant_selfref.txt`（原句两端补静音后的参考音频）；长句「わかった。それじゃあ、ふたりでたくさん背徳的なこと、しようね……」使用 `reference/presets/backtoku_orig.wav`（原版整句，同时作为参考音与校准目标）和 `backtoku_ref.txt`。这些文件只随成品包分发，不在界面的参考语气下拉框中显示。

> 压缩包内的预设参考音频同样来自游戏原声，仅随包分发，**不会上传到公开仓库**（`.gitignore` 已忽略 `reference/**/*.wav` 与 `*.txt`）。

## 使用自己的参考音频

1. 找一段 **5–10 秒**、干净、只有人声、没有 BGM/音效的日语台词。
2. 转成 WAV（16-bit PCM，32 kHz 或 44.1 kHz 均可），放到 `reference\ref.wav`。
3. 把这段音频的**逐字日文台词**写入 `reference\ref_text.txt`。
   只写台词本身，不要加引号、时间轴或说话人标签。
4. 在 `config.json` 中把 `ref_audio` / `ref_text` 指向你的文件；也可以把它加入 `ref_presets` 作为新预设。

## 建议

- 参考音频越长越干净，克隆越稳；6–8 秒通常足够。
- 参考音频的情绪和基频会影响输出语气；高音参考音会让合成基频升高。
- 文本必须与音频逐字一致，否则会出现漏字、重复或怪音。
- 不要使用带背景音乐、混响、多人说话或电话音质的片段。

## 版权

参考音频的版权归其原权利人所有。请勿将游戏原声上传到本仓库或模型仓库。
