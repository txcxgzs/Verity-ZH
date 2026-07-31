# Verity 5.7.3 完整简体中文版

面向 Minecraft Java 玩家制作的 Verity JE 5.7.3 简体中文版本，包含界面、提示、聊天约束及中文语音适配。

## 新手直接下载

- **第一步：[下载一键安装器](https://github.com/txcxgzs/Verity-ZH/releases/latest/download/Verity-ZH-Installer.exe)**
- **需要中文语音：[下载中文语音助手](https://github.com/txcxgzs/Verity-ZH/releases/latest/download/Verity%E4%B8%AD%E6%96%87%E8%AF%AD%E9%9F%B3%E5%8A%A9%E6%89%8B-%E7%8E%B0%E4%BB%A3%E7%89%88.zip)**
- **第一次使用：[按这份五步教程操作](docs/新手快速上手.md)**

只想打字聊天的玩家下载第一个文件即可；需要 Verity 说中文、听懂中文麦克风时，再下载第二个文件。

本项目采用本地生成方式：安装器从 Modrinth 官方 CDN 下载原版，校验 SHA-512，在玩家电脑上应用中文补丁，再校验生成结果。仓库和安装器本身不携带 Verity 官方 JAR。

> **MiMoTTSFree（MiMo TTS Free）**：本整合重点推荐的中文语音方案，使用小米 MiMo-V2.5-TTS 生成自然中文语音。小米官方目前将该模型标注为“限时免费”，不是永久免费的承诺。本项目没有接受小米或任何 LLM 服务商赞助，也不存在官方合作关系。

## 能做什么

- Verity 菜单、提示、指令反馈与主要硬编码文本简体中文化。
- 强制 Verity 面向玩家的聊天内容使用简体中文，同时保留动作 ID 和 JSON 字段格式。
- 支持外部 OpenAI Chat Completions 兼容 LLM，不绑定某一家服务商。
- 通过中文语音助手接入 MiMo-V2.5-TTS 和 MiMo-V2.5-ASR。
- 使用“茉莉”等中文音色朗读 Verity 回复，并支持中文麦克风识别。

## 环境要求

- Minecraft Java Edition 1.20.1
- Minecraft Forge 47.x，测试版本为 47.4.22
- GeckoLib 4.8.4（Forge 1.20.1）
- YetAnotherConfigLib / YACL 3.6.6（Forge 1.20.1）
- 一个支持 `/chat/completions` 的外部 LLM API
- 如需中文语音：小米 MiMo API Key 和中文语音助手

Forge、Fabric、NeoForge 的模组不能混用；前置版本也必须对应 Minecraft 1.20.1。

## 第一步：生成中文版 JAR

1. 从 GitHub Releases 下载 `Verity-ZH-Installer.exe`。
2. 双击运行，阅读许可说明并勾选确认。
3. 选择输出目录，点击“下载并生成中文版”。
4. 安装器会自动完成：官方下载 → SHA-512 校验 → 中文补丁 → 成品 SHA-256 校验。
5. 成功后会得到：

```text
Verity-5.7.3-Forge-1.20.1-完整简体中文-MiMo茉莉.jar
```

如果 Windows SmartScreen 提示“未知发布者”，是因为社区构建没有购买代码签名证书。请只从本仓库 Release 下载，并核对 Release 中公布的 SHA-256。

## 第二步：安装模组

将下面三个 JAR 放进同一个 Minecraft 实例的 `mods` 文件夹：

```text
Verity-5.7.3-Forge-1.20.1-完整简体中文-MiMo茉莉.jar
geckolib-forge-1.20.1-4.8.4.jar
yet_another_config_lib_v3-3.6.6+1.20.1-forge.jar
```

不要解压 JAR，也不要同时放入官方 Verity JAR 和中文版 JAR，否则 Forge 会报告重复模组。

PCL2 开启版本隔离时，`mods` 通常在：

```text
.minecraft\versions\你的1.20.1-Forge版本\mods
```

启动游戏，在主菜单打开：

```text
模组 → Verity Forge 简体中文版 → 配置
```

## 第三步：连接外部 LLM

Verity 的“大脑”和中文语音是两套独立服务：

| 服务 | 作用 | Key 填写位置 |
|---|---|---|
| 外部 LLM | 聊天、判断和游戏动作 | Verity 游戏内“AI 设置” |
| 小米 MiMo | 中文 TTS 和中文麦克风识别 | 中文语音助手窗口 |

不要把 MiMo Key 填进游戏，也不要把外部 LLM Key 填进语音助手。

### 通用配置方式

外部服务需要兼容 OpenAI 的 `POST /chat/completions` 请求和响应格式。进入 Verity 配置后填写：

**AI 设置：**

```text
API 密钥：你的外部 LLM API Key
AI 服务商：GROQ
AI 智能等级：INTELLIGENT
```

这里选择 `GROQ` 只是为了通过 Verity 原版界面的必选项。打开下面的“使用 Ollama”后，请求会走自定义地址，并不代表实际使用 Groq。

**本地大模型：**

```text
使用 Ollama：开启
LiteLLM 地址：https://你的服务商域名/v1/
Ollama AI 模型：服务商提供的模型 ID
思考模式：关闭
```

虽然设置名写着 `Ollama` 和 `LiteLLM`，这里实际上可以连接任何兼容 OpenAI Chat Completions 的外部服务。

地址末尾建议保留 `/`。Verity 会继续拼接 `chat/completions`，例如：

```text
填写：https://api.example.com/v1/
请求：https://api.example.com/v1/chat/completions
```

### OpenRouter URL 示例

下面只是一个 URL 格式示范，不是赞助或唯一推荐：

```text
API 密钥：你的 OpenRouter API Key
AI 服务商：GROQ
使用 Ollama：开启
LiteLLM 地址：https://openrouter.ai/api/v1/
Ollama AI 模型：openai/gpt-4o-mini
思考模式：关闭
```

模型 ID 必须使用服务商后台实际提供的名称。选择能够稳定遵循指令并输出 JSON 的聊天模型；模型太弱时，Verity 可能能说话但不会正确执行游戏动作。

## 第四步：配置 MiMoTTSFree 中文语音

MiMo 不是聊天模型的强制选择，只负责本方案中的中文语音合成和语音识别。不开语音也可以正常使用外部 LLM 与 Verity 打字聊天。

1. 完整解压 Release 中的 `Verity中文语音助手-现代版.zip`。
2. 双击 `启动Verity中文语音助手.exe`，不要直接在压缩包预览窗口运行。
3. 填入小米 MiMo API Key。
4. 音色选择 `茉莉`。
5. 点击“测试连接”，成功后点击“保存并启动”。
6. 确认状态显示“运行中”，游戏期间不要关闭助手。

助手默认监听：

```text
http://127.0.0.1:8880/v1/
```

然后在 Verity 中配置：

**AI 设置：**

```text
使用文字转语音：开启
使用系统语音：关闭
使用离线 AI 语音：关闭
使用离线语音识别：关闭
```

**本地大模型：**

```text
使用 Kokoro：开启
Kokoro FastAPI 地址：http://127.0.0.1:8880/v1/
语音 AI 模型：mimo-v2.5-tts
Kokoro 音色：保持默认（实际音色由语音助手窗口决定）

使用本地 Whisper：开启
本地 Whisper 地址：http://127.0.0.1:8880/v1/
STT 模型：mimo-v2.5-asr
```

点击右下角“保存更改”。完整逐项说明和故障排查见 [配置指南](docs/配置指南.md)。

## 最终配置速查

```text
[外部 LLM]
游戏内 API 密钥：外部 LLM Key
使用 Ollama：开启
LiteLLM 地址：https://你的服务商域名/v1/
Ollama AI 模型：你的模型 ID

[MiMoTTSFree / ASR]
语音助手内 API 密钥：MiMo Key
助手状态：运行中
助手地址：http://127.0.0.1:8880/v1/
TTS 模型：mimo-v2.5-tts
ASR 模型：mimo-v2.5-asr
中文音色：茉莉
```

## 常见问题

### Verity 完全不回复

- 检查外部 LLM Key 是否填在游戏内。
- 检查“使用 Ollama”是否开启。
- 检查 Base URL 最终能否组成 `/v1/chat/completions`。
- 检查模型 ID 是否与服务商后台完全一致。
- `401/403` 通常是 Key 或账户权限问题；`404` 通常是 URL 或接口不兼容；`429` 通常是额度或频率限制。

### 有文字但没有中文语音

- 检查语音助手是否仍显示“运行中”。
- 检查“使用文字转语音”和“使用 Kokoro”是否开启。
- 检查 Kokoro 地址是否为 `http://127.0.0.1:8880/v1/`。
- 检查 TTS 模型是否为 `mimo-v2.5-tts`。
- 检查 MiMo Key、当前免费额度及 Windows 防火墙。

### 麦克风没有中文识别

- 检查“使用离线语音识别”是否关闭，“使用本地 Whisper”是否开启。
- 检查 STT 地址和模型 `mimo-v2.5-asr`。
- 在 Windows 隐私设置中允许 Minecraft/Java 使用麦克风。

## 校验信息

```text
官方版本 ID：yAt0wv1Z
官方文件大小：246481139 字节
官方 JAR SHA-512：15cd8d895788f4859ecf442b7a970c8bca3b30db99aa170639b5f003a18b0f0255bdf5b042eb95a686ac51ecec80afbfeb766654c3471f5cc890664982cd9c81
生成结果 SHA-256：c0e26a1c548d7b869fc5dd8dbb5015db137f065809a6d9abc47fdeefbcc2b51f
```

## 开发与构建

```powershell
python .\scripts\installer.py
python .\scripts\patch_verity_zh.py C:\路径\verity-5.7.3.jar -o Verity-5.7.3-简体中文.jar
python -m pip install pyinstaller
.\build.ps1
```

## 许可与声明

Verity JE 官方页面标注为 **All Rights Reserved**。本仓库的 MIT License 只覆盖本项目自行编写的安装器、补丁工具和中文内容，不授予任何 Verity 官方代码或素材的权利。

- [Verity JE 5.7.3 官方 Modrinth 页面](https://modrinth.com/mod/verity-je-official/version/yAt0wv1Z)
- [Verity JE 官方 CurseForge 页面](https://www.curseforge.com/minecraft/mc-mods/verity-je)
- [MiMo-V2.5-TTS 官方页面](https://mimo.mi.com/models/zh-CN/mimo-v2.5-tts)
- [OpenRouter API URL 格式参考](https://openrouter.ai/docs/quickstart)
- 不要公开分发生成后的完整中文版 JAR。
- 不要提交 API Key、玩家配置、日志或录音。
- 本项目与上述项目及公司均无隶属、赞助或官方合作关系。

安装器不收集遥测数据。官方 JAR 缓存在 `%LOCALAPPDATA%\VerityZHInstaller\cache`；语音助手配置中的 Key 只应保存在玩家本机。其他说明见 [NOTICE](NOTICE)。
