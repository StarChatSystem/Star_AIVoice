# FEMME Voice Model Card

## 基本信息

| 项 | 值 |
|---|---|
| 模型名称 | FEMME Voice Model |
| 版本 | v1.1（二次微调） |
| 底座 | GPT-SoVITS v2Pro |
| 语言 | 日语为主 |
| 采样率 | 32 kHz |
| 文件 | `FEMME-e15.ckpt`（GPT）、`FEMME_e12_s4248.pth`（SoVITS） |
| SHA-256 | GPT `738f02fe7357b3672155fbeff380289ebe6f6ba76da1ab9fa5bfb98a485c47b0`<br>SoVITS `f877b761b1ff436c55f0930a1f27acdb42164a1fefd4a79d6e4464dc8f229bbe` |
| 许可 | FEMME Voice Model License 1.0（非商用、仅研究） |
| 项目 | https://github.com/StarChatSystem/Star_AIVoice |

## 训练数据

| 项 | 值 |
|---|---|
| 来源 | 《酒鬼女神的酒诡》(PUKEY GODDESS SHOT TRICK) 游戏语音 |
| 片段数 | 276 条原始台词；二次微调加权为 354 条（78 条特殊短句重复一次） |
| 总时长 | 原始约 27.5 分钟 |
| 音频类型 | 角色 FEMME 的日语台词（BAR_TALK 198 / BAR_F_START 18 / BAR_F_NEXTBATTLE 14 / BATTLE_F-TRICK 46） |
| 转写 | faster-whisper large-v3-turbo（日语） |
| 数据筛选 | 仅保留能稳定转写出文本的干净人声 |
| 二次微调加权 | BATTLE_F-TRICK / BAR_F_START / BAR_F_NEXTBATTLE 三类特殊短句与醉态台词各重复一次 |

## 训练配置

| 项 | 值 |
|---|---|
| 一阶段（v1.0） | SoVITS 8 epochs、GPT 10 epochs，batch size 1 |
| 二次微调（v1.1） | 从 v1.0 权重热启动续训：SoVITS 再 4 epochs（共 12）、GPT 再 5 epochs（共 15） |
| GPT top-3 准确率 | v1.0 约 96.3%；v1.1 二次微调训练集约 99.3–99.5% |
| 推理精度 | fp32（4GB 显存下 fp16 会产生 NaN/静音） |

## 评测与语气参考

同一套 276 条台词、默认日常参考音下，与原始音频的频谱/基频综合偏差（越低越接近原声）：

| 类别 | v1.0（e8） | v1.1（e12） |
|---|---:|---:|
| 全部 276 条 | 2.38 | **2.17** |
| BAR_TALK（198） | 1.01 | **0.64** |
| BAR_F_START（18） | **1.34** | 2.32 |
| BAR_F_NEXTBATTLE（14） | 4.70 | **3.02** |
| BATTLE_F-TRICK（46） | **8.01** | 8.48 |

特殊短句的基频偏高，单用默认参考音（约 332 Hz）难以还原；因此 v1.1 引入四套参考语气
（日常 / 战斗·技能 / 挑逗 / 醉态·撒娇）。在 6 条代表台词上：

- v1.1 权重 + 「战斗/技能」参考：均分 **0.99**（v1.0 为 2.95），战斗/技能短句最接近原声；
- v1.1 权重 + 「醉态/撒娇」参考：均分 1.68（v1.0 为 2.37）；
- 「挑逗」参考在 v1.0 上更稳（1.38 vs 3.54）。

建议：普通对白用「日常」，战斗/技能短句用「战斗/技能」，醉态台词用「醉态/撒娇」。

## 预期用途

- 个人学习、技术研究、非商业演示
- 中文 → 日语 → FEMME 风格语音合成
- 日语台词直接合成

## 限制

- 中文/英文输入可用，但会带日语口音与少量沙感/电流声。
- 混合语言效果较差。
- 默认参考音生成的基频偏低，特殊短句建议切换对应语气预设。
- 多语气参考并非对所有台词都有效，个别台词在其他预设下可能变差。
- 参考音频的质量、情绪、长度会明显影响输出。
- 可能复现训练数据中的短句片段。
- 不能保证生成内容的事实准确性或安全性。

## 伦理与法律

- **禁止**冒充真人、诈骗、骚扰、诽谤、色情、政治或违法用途。
- 发布生成音频时应标注“AI 合成”。
- 模型基于游戏语音衍生，角色、语音、商标权利归原权利人所有。
- 本项目与游戏开发商/发行商无关联、未获授权。
- 仅限非商业研究使用；不得转售或提供付费服务。
- 权利人要求删除时立即下架。

## 引用

```bibtex
@misc{star_aivoice_femme_2026,
  title  = {Star_AIVoice FEMME Voice Model},
  year   = {2026},
  note   = {GPT-SoVITS v2Pro fine-tune, non-commercial research use only},
  url    = {https://github.com/StarChatSystem/Star_AIVoice-Model}
}
```
