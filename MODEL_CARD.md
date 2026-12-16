# FEMME Voice Model Card

## 基本信息

| 项 | 值 |
|---|---|
| 模型名称 | FEMME Voice Model |
| 版本 | v1.0 |
| 底座 | GPT-SoVITS v2Pro |
| 语言 | 日语为主 |
| 采样率 | 32 kHz |
| 文件 | `FEMME-e10.ckpt`（GPT）、`FEMME_e8_s2208.pth`（SoVITS） |
| 许可 | FEMME Voice Model License 1.0（非商用、仅研究） |
| 项目 | https://github.com/StarChatSystem/Star_AIVoice |

## 训练数据

| 项 | 值 |
|---|---|
| 来源 | 《酒鬼女神的酒诡》(PUKEY GODDESS SHOT TRICK) 游戏语音 |
| 片段数 | 276 条 |
| 总时长 | 约 27.5 分钟 |
| 音频类型 | 角色 FEMME 的日语台词 |
| 转写 | faster-whisper large-v3-turbo（日语） |
| 数据筛选 | 仅保留能稳定转写出文本的干净人声 |

## 训练配置

| 项 | 值 |
|---|---|
| SoVITS epochs | 8 |
| GPT epochs | 10 |
| batch size | 1 |
| GPT top-3 准确率 | 96.3% |
| 推理精度 | fp32（4GB 显存下 fp16 会产生 NaN/静音） |

## 预期用途

- 个人学习、技术研究、非商业演示
- 中文 → 日语 → FEMME 风格语音合成
- 日语台词直接合成

## 限制

- 中文/英文输入可用，但会带日语口音与少量沙感/电流声。
- 混合语言效果较差。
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
