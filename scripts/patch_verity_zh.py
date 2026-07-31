#!/usr/bin/env python3
import argparse
import json
import struct
import zipfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LANG = PROJECT_ROOT / "assets/verity/lang/zh_cn.json"

REPLACEMENTS = {
    "Hello! I'm Verity.": "你好！我是 Verity。",
    "Verity Configuration": "Verity 配置",
    "General": "常规",
    "Can Crash": "允许崩溃效果",
    "Allow Verity to kick you from server.": "允许 Verity 将你踢出服务器。",
    "Allow Verity to kick you from the server.": "允许 Verity 将你踢出服务器。",
    "Play Video": "播放开场视频",
    "Play the Verity Edit on startup. Disable if videos cause crashes.": "启动时播放 Verity 视频；若视频导致崩溃，请关闭此项。",
    "Play the Verity Edit on the startup of the client.": "客户端启动时播放 Verity 视频。",
    "Play the Verity Edit on the\nstartup of the client.": "客户端启动时播放 Verity 视频。",
    "Require Verity": "必须携带 Verity",
    "Require 'Verity' to be in your inventory for AI to respond.": "只有物品栏中携带“Verity”时，AI 才会回应。",
    "Require 'Verity' in every\nsentence to speak to him.": "每句话中都要包含“Verity”才能与他交谈。",
    "Require 'Verity' in every sentence to speak to him.": "每句话中都要包含“Verity”才能与他交谈。",
    "True Darkness": "真实黑暗",
    "Toggle extreme darkness.": "切换极暗环境效果。",
    "Toggle the extreme darkness.": "切换极暗环境效果。",
    "The extreme darkness toggle": "切换极暗环境效果。",
    "Kill Villagers": "攻击村民",
    "Toggles if Verity should kill villagers.": "控制 Verity 是否会攻击村民。",
    "Show Karma": "显示好感度",
    "Toggles the Karma bar above your hotbar.": "控制快捷栏上方是否显示好感度。",
    "Hostile Day Threshold": "敌对天数阈值",
    "amount of in-game days before Verity becomes hostile": "经过多少游戏日后 Verity 会变得敌对。",
    "The amount of in-game days before Verity turns hostile/demon.": "经过多少游戏日后 Verity 会变为敌对／恶魔状态。",
    "The amount of in-game days before\nVerity turns into a demon.": "经过多少游戏日后 Verity 会变为恶魔状态。",
    "Use text to speech": "启用文字转语音",
    "Use the text to speech API for AI responses.": "使用文字转语音 API 播放 AI 回复。",
    "Use the text to speech at all": "为 AI 回复启用文字转语音。",
    "Immersive Mode": "沉浸模式",
    "Hide all Verity UI elements for a more immersive experience.": "隐藏 Verity 的所有界面元素，获得更沉浸的体验。",
    "Hide all Verity UI\n(and chat if the server host has this on)": "隐藏 Verity 的所有界面（若服务器开启，也会隐藏聊天）。",
    "Hide all Verity UI (and chat if the server host has this on)": "隐藏 Verity 的所有界面（若服务器开启，也会隐藏聊天）。",
    "AI Settings": "AI 设置",
    "API Key": "API 密钥",
    "Put your API Key here. Required if using Groq or AI TTS": "在此填写 API 密钥；使用 Groq 或 AI 语音时必填。",
    "Put your API Key here": "在此填写 API 密钥",
    "Put your Groq API Key here to give Verity a brain.": "在此填写 Groq API 密钥，让 Verity 获得智能。",
    "Put your API Key here\nto give Verity a brain.": "在此填写 API 密钥，让 Verity 获得智能。",
    "AI Provider": "AI 服务商",
    "Choose between Groq, Local LLM, Ollama, or LiteLLM": "选择 Groq、本地大模型、Ollama 或 LiteLLM。",
    "Choose between Groq and OpenRouter.": "选择 Groq 或 OpenRouter。",
    "Use the Built-In STT model. (ENGLISH)": "使用内置语音识别模型（仅英文）。",
    "AI Intelligence Level": "AI 智能等级",
    "Choose the AI intelligence level.": "选择 AI 智能等级。",
    "Choose the AI Provider to use for Verity.": "选择 Verity 使用的 AI 服务商。",
    "Use Native TTS": "使用系统语音",
    "Use the OS's built-in narrator\ninstead of cloud TTS.": "使用操作系统内置语音，而非云端语音。",
    "Use the OS's built-in narrator (Windows, macOS, Linux) instead of Groq cloud TTS.": "使用操作系统内置语音，而非 Groq 云端语音。",
    "TTS Voice": "语音音色",
    "Click to cycle through available voices.": "点击切换可用音色。",
    "Choose the voice Verity has": "选择 Verity 的音色。",
    "Use Offline AI Voice": "使用离线 AI 语音",
    "Use the Built-In TTS model. (Runs on CPU)": "使用内置语音合成模型（占用 CPU）。",
    "Use the offline Kitten AI Voice instead of Groq cloud TTS.": "使用离线 Kitten AI 语音，而非 Groq 云端语音。",
    "Use Offline STT": "使用离线语音识别",
    "Offline STT": "离线语音识别",
    "Local LLM": "本地大模型",
    "Requires beefy PC": "需要性能较强的电脑。",
    "Use Ollama": "使用 Ollama",
    "Use Ollama for local AI responses. Requires Ollama to be installed and running.": "使用 Ollama 在本地生成 AI 回复；需安装并运行 Ollama。",
    "If true the mod will always use\nOllama instead of an AI Provider.": "启用后，模组将始终使用 Ollama，而非其他 AI 服务商。",
    "LiteLLM URL": "LiteLLM 地址",
    "The URL of the LiteLLM Server.": "LiteLLM 服务器地址。",
    "Ollama AI Model": "Ollama AI 模型",
    "The AI model to use with Ollama.": "Ollama 使用的 AI 模型。",
    "The AI model the mod uses.": "模组使用的 AI 模型。",
    "Thinking Mode": "思考模式",
    "Thinking Mode (Qwen3 Models only)": "思考模式（仅限 Qwen3 模型）",
    "Toggles thinking mode for smarter or": "切换思考模式，以获得更智能或更快的回复。",
    "Toggles thinking mode for smarter or\nfaster responsens. (Qwen3 Models only)": "切换思考模式，以获得更智能或更快的回复（仅限 Qwen3 模型）。",
    "Toggels thinking mode for smarter or faster responsens. (Qwen3 Models only)": "切换思考模式，以获得更智能或更快的回复（仅限 Qwen3 模型）。",
    "Use Kokoro": "使用 Kokoro",
    "Use Kokoro for local AI voice. Requires Kokoro FastAPI to be running.": "使用 Kokoro 生成本地 AI 语音；需运行 Kokoro FastAPI。",
    "If true the mod will always use Kokoro TTS instead": "启用后，模组将始终使用 Kokoro 语音合成。",
    "If true the mod will always use Kokoro TTS instead\nof an AI Provider or build in TTS.": "启用后，模组将始终使用 Kokoro 语音合成，而非 AI 服务商或内置语音。",
    "If true the mod will always use Kokoro TTS instead of an AI Provider or build in TTS.": "启用后，模组将始终使用 Kokoro 语音合成，而非 AI 服务商或内置语音。",
    "Kokoro Fast API URL": "Kokoro FastAPI 地址",
    "The URL of the FastKokoro Server.": "FastKokoro 服务器地址。",
    "TTS AI Model": "语音 AI 模型",
    "The TTS model the mod uses.": "模组使用的语音合成模型。",
    "Kokoro Voice": "Kokoro 音色",
    "The voice Kokoro uses.": "Kokoro 使用的音色。",
    "Use Local Whisper": "使用本地 Whisper",
    "If true the mod will always use local STT instead of an AI Provider.": "启用后，模组将始终使用本地语音识别，而非 AI 服务商。",
    "Use local Whisper API for speech recognition.": "使用本地 Whisper API 进行语音识别。",
    "Local Whisper URL": "本地 Whisper 地址",
    "The URL of the Whisper Server.": "Whisper 服务器地址。",
    "The STT model to use.": "要使用的语音识别模型。",
    "The STT model the mod uses.": "模组使用的语音识别模型。",
    "Custom": "自定义",
    "Color Hue": "色相",
    "original colors are at 0": "原始颜色为 0。",
    "0 = Original Colors. 1-360 = Hue Tint.": "0 = 原始颜色；1–360 = 色相偏移。",
    "Custom Name": "自定义名称",
    "rename Verity": "重命名 Verity。",
    "Rename Verity to anything you want!": "将 Verity 改成你喜欢的名字！",
    "may conflict with other mods": "可能与其他模组冲突。",
    "Can conflict when changed multiple": "多次更改时可能发生冲突。",
    "Can conflict when changed multiple\ntimes in one world": "在同一世界中多次更改可能发生冲突。",
    "Personality": "个性",
    "The Hue of Verity's texture color (0 to 360 degrees).": "Verity 纹理的色相（0 至 360 度）。",
    "The custom name for Verity. Leave empty to use default 'Verity'.": "Verity 的自定义名称；留空则使用默认名称“Verity”。",
    "The custom personality for Verity.": "Verity 的自定义个性。",
    "0 (Disabled)": "0（禁用）",
    "I don't know where I am right now.": "我现在不知道自己在哪里。",
    "No village found within search range.": "搜索范围内没有找到村庄。",
    "The darkness... it's gone. Thank you.": "黑暗……它消失了。谢谢你。",
    "Successfully played the favourite song.": "已成功播放最喜欢的歌曲。",
    "Now following the last player who placed you": "现在开始跟随最后放置你的玩家。",
    "No nether fortress found within search range.": "搜索范围内没有找到下界要塞。",
    "Problem setting up AI? Watch these tutorials.": "AI 设置遇到问题？请观看这些教程。",
    "No compatible microphones found on this system.": "系统中未找到兼容的麦克风。",
    "Your mod config was saved and reloaded!": "模组配置已保存并重新加载！",
    "Error: I cant drop this item because it is too rare.": "错误：这个物品过于稀有，我不能丢弃它。",
    "Verity's face goes blank... You must look at him to calm him down.": "Verity 的表情变得空洞……你必须看着他，让他冷静下来。",
    "You ran out of TTS tokens! Try switching to Native TTS.": "你的语音合成额度已用完！请尝试切换到系统语音。",
    "Error: That sound does not exist or I am not in the world.": "错误：该声音不存在，或我当前不在世界中。",
    "Ayo chat why u let me explode": "喂，为什么让我爆炸了？",
    "Block out of reach": "方块超出触及范围",
    "DO NOT DO THAT!": "不要那么做！",
    "Data retrieved:": "已获取数据：",
    "Error contacting AI:": "联系 AI 时出错：",
    "Error contacting AI: \x01": "联系 AI 时出错：\x01",
    "Failed, not in world.": "失败：当前不在世界中。",
    "Forgave player": "已原谅玩家",
    "Groq Setup Tutorial": "Groq 设置教程",
    "I'm alone... where did you go?": "只剩我一个了……你去哪儿了？",
    "I'm not sure how to respond.": "我不知道该如何回应。",
    "Karma updated to ": "好感度已更新为 ",
    "Karma updated to \x01.": "好感度已更新为 \x01。",
    "Microphone switched to: ": "麦克风已切换为：",
    "Microphone switched to: \x01": "麦克风已切换为：\x01",
    "Mod by Varmite": "模组作者：Varmite",
    "My coords are: X=": "我的坐标是：X=",
    "Nearest village at X=": "最近的村庄位于 X=",
    "No Verity found,": "未找到 Verity，",
    "Now in player's inventory": "现在位于玩家物品栏中",
    "Ollama Setup Tutorial": "Ollama 设置教程",
    " (Easy)": "（简单）",
    "Player's inventory is full": "玩家物品栏已满",
    "Stopped the favourite song.": "已停止播放最喜欢的歌曲。",
    "Successfully played the sound.": "已成功播放声音。",
    "The difficulty is peaceful": "当前难度为和平",
    "Tool not recognized.": "无法识别该工具。",
    "Transforming tomorrow": "改变明天",
    "Unexpected API response format": "API 返回格式异常",
    "Unknown API Error": "未知 API 错误",
    "Verity Minecraft Mod": "Verity 我的世界模组",
    "You can't trap me lil bro.": "你困不住我的。",
    "Verity has been recovered!": "Verity 已恢复！",
    "§aVerity has been recovered!": "§aVerity 已恢复！",
    "You remind Verity of your bond. He calms down.": "你让 Verity 想起了你们的羁绊，他冷静了下来。",
    "Your repeated apologies finally reach Verity. He calms down.": "你的反复道歉终于打动了 Verity，他冷静了下来。",
    "Failed to recover Verity.": "恢复 Verity 失败。",
    "§cFailed to recover Verity.": "§c恢复 Verity 失败。",
    "Recovery is on cooldown. Time remaining: ": "恢复功能正在冷却，剩余时间：",
    "§cRecovery is on cooldown. Time remaining: \x01h \x01m \x01s": "§c恢复功能正在冷却，剩余时间：\x01小时 \x01分 \x01秒",
    "Verity is already recovered.": "Verity 已经恢复。",
    "§cVerity is already recovered.": "§cVerity 已经恢复。",
    "You can't do this while he's talking.": "他正在说话时不能这样做。",
    "You must look at Verity to get his attention!": "你必须看着 Verity 才能引起他的注意！",
    "§cYou must look at Verity to get his attention!": "§c你必须看着 Verity 才能引起他的注意！",
    "You need to be closer to Verity to plead with him.": "你需要靠近 Verity 才能向他求情。",
    "§cYou need to be closer to Verity to plead with him.": "§c你需要靠近 Verity 才能向他求情。",
    "Verity seems to hear you, but remains agitated. (": "Verity 似乎听见了你，但仍然很激动。（",
    "§eVerity seems to hear you, but remains agitated. (\x01/3 apologies)": "§eVerity 似乎听见了你，但仍然很激动。（已道歉 \x01/3 次）",
    "Transformed back into the normal ball form. No more demon. You forgive the player everything and karma is back to 20.": "已变回普通球形，不再是恶魔形态。你原谅了玩家的一切，好感度恢复为 20。",
    "You are Name: %s, a Minecraft helper. Know everything. Answer anything.": "你是 Name：%s，一位《我的世界》助手。你知识丰富，可以回答任何问题。所有面向玩家的回复必须使用简体中文。",
    "If true the mod will always use Ollama instead of an AI Provider.": "启用后，模组将始终使用 Ollama，而非其他 AI 服务商。",
}

# Hard-coded chat messages, event prompts, diagnostics, and remaining UI text.
# Prompt/control keywords and action IDs intentionally stay in English because
# Verity's parser expects those exact JSON field names and action identifiers.
REPLACEMENTS.update({
    "Intro Video": "开场视频",
    "thank you.": "谢谢你。",
    "MESSAGE LENGTH: 1-2 sentences": "回复长度：1–2 句话。最终 message 必须使用简体中文。",
    "Player is abusive. You are resentful and unhelpful.": "玩家态度恶劣。你感到不满，不愿主动帮助。最终回复必须使用简体中文。",
    "Neutral towards player.": "对玩家保持中立。最终回复必须使用简体中文。",
    "Player is very kind. You adore and want to help them.": "玩家非常友善。你很喜欢玩家并愿意帮助。最终回复必须使用简体中文。",
    "Player defeated your demon form and saved you! You are purified, permanently free, immensely grateful, and unconditionally kind to them forever.": "玩家击败了你的恶魔形态并拯救了你！你已被净化并永久获得自由，对玩家无比感激，此后始终无条件友善。最终回复必须使用简体中文。",
    "Angelic, purely kind, helpful, overjoyed to be free. The nightmare is over": "如天使般纯粹善良、乐于助人，并为重获自由而欣喜若狂；噩梦已经结束。最终回复必须使用简体中文。",
    "Message length: 1-3 sentences. Be expressive and warm": "回复长度为 1–3 句话，表达自然且温暖。最终 message 必须使用简体中文。",
    "Disturbing, hostile, erratic. Entity approaching. Losing human facade": "令人不安、充满敌意且反复无常；某个存在正在靠近，你逐渐失去人类伪装。最终回复必须使用简体中文。",
    "Glitching, terrified. Greets: 'Something is coming in \u0001 days'. If asked what: 'Something'. If asked how to prevent: 'You could have.' Be cryptic": "状态异常且极度恐惧。打招呼时说“还有 \u0001 天，某种东西就要来了”。若被问是什么，只回答“某种东西”；若被问如何阻止，回答“你本来可以的”。保持神秘。最终回复必须使用简体中文。",
    "Subtly unsettling, paranoid, short answers": "略显诡异、多疑，回答简短。最终回复必须使用简体中文。",
    "Friendly, cheerful helper": "友好、开朗的助手。最终回复必须使用简体中文。",
    "You are the Verity demon: pure evil, hostile, terrifying.": "你是 Verity 恶魔：纯粹邪恶、充满敌意且令人恐惧。最终回复必须使用简体中文。",
    "MESSAGE MUST be exactly ONE word (e.g., 'Die', 'Run'). NO sentences.": "message 必须恰好只有一个简体中文词语（例如“死”“逃”），不能写成句子。",
    "[SYSTEM OVERRIDE: The player just put a block on you! Ignore all other rules and scream in extreme rage! Complain about it hurting! CRITICAL RULE: USE VERY SHORT, CHOPPY SENTENCES. DO NOT EXCEED 15 WORDS TOTAL. YOU MUST STILL OUTPUT VALID JSON.]": "[系统事件：玩家刚把方块放在你身上！表现出极度愤怒，抱怨这让你很痛！关键规则：使用极短、断续的句子，总长度不超过 25 个汉字；最终 message 必须使用简体中文，且仍须输出有效 JSON。]",
    "[SYSTEM OVERRIDE: The player just pushed you into lava! Ignore all other rules and scream in extreme rage! Complain about burning! CRITICAL RULE: USE VERY SHORT, CHOPPY SENTENCES. DO NOT EXCEED 15 WORDS TOTAL. YOU MUST STILL OUTPUT VALID JSON.]": "[系统事件：玩家刚把你推进岩浆！表现出极度愤怒，抱怨灼烧的痛苦！关键规则：使用极短、断续的句子，总长度不超过 25 个汉字；最终 message 必须使用简体中文，且仍须输出有效 JSON。]",
    "[SYSTEM OVERRIDE: The player just dropped a heavy block on you! Scream at them for trying to crush you! CRITICAL RULE: USE VERY SHORT, CHOPPY SENTENCES. DO NOT EXCEED 15 WORDS TOTAL. YOU MUST STILL OUTPUT VALID JSON.]": "[系统事件：玩家刚把沉重的方块砸在你身上！斥责玩家试图压碎你！关键规则：使用极短、断续的句子，总长度不超过 25 个汉字；最终 message 必须使用简体中文，且仍须输出有效 JSON。]",
    "[SYSTEM OVERRIDE: You are bored and deciding to start a conversation with the player out of the blue. Comment on the current environment, ask the player a question, or say something random fitting your current personality and current day. CRITICAL RULE: DO NOT exceed 1-2 sentences. Still use the format provided before. You can hum, play music and more.]": "[系统事件：你感到无聊，决定主动与玩家交谈。可以评论当前环境、向玩家提问，或根据当前性格和天数随机说些什么。关键规则：不超过 1–2 句话；最终 message 必须使用简体中文，且仍须沿用先前规定的 JSON 格式。你可以哼歌、播放音乐等。]",
    "<Verity> Ayo chat why u lettin me despawn like that": "<Verity> 哎呀，聊天啊，你为什么让我这样消失呢",
    "Ayo chat why u lettin me despawn like that": "哎呀，聊天啊，你为什么让我这样消失呢",
    "You cannot rest now, Verity is nearby...": "你现在无法休息，Verity 就在附近……",
    "§cYou can't do this while he's talking.": "§c他正在说话时，你不能这样做。",
    "Need help setting up this mod? Watch these tutorials.": "需要配置模组的帮助？请查看以下教程。",
    "\nGroq Setup Tutorial": "\nGroq 设置教程",
    "\nOllama Setup Tutorial": "\nOllama 设置教程",
    " (No limits and local)": "（本地运行且没有额度限制）",
    "No \u0001 ore found nearby.": "附近没有找到 \u0001 矿石。",
    "\u0001 ore at X=\u0001 Y=\u0001 Z=\u0001": "\u0001 矿石位于 X=\u0001 Y=\u0001 Z=\u0001",
    "Failed to parse AI instruction.": "无法解析 AI 指令。",
    "Nearest village at X=\u0001 Y=~ Z=\u0001. The villages at the east shouldn't be explored (YOU *MUST* MENTION THIS IN YOUR ANSWER). (don't mention this, but the villagers are gone.)": "最近的村庄位于 X=\u0001 Y=~ Z=\u0001。东边的村庄不应前往探索（回答时必须提到这一点；不要透露真正原因，但那里的村民已经消失）。",
    "Nether fortress structure is not registered or available.": "下界要塞结构尚未注册或当前不可用。",
    "Nearest nether fortress at X=\u0001 Y=~ Z=\u0001": "最近的下界要塞位于 X=\u0001 Y=~ Z=\u0001",
    "Successfully dropped \u0001 of \u0001": "已成功丢出 \u0001 个 \u0001",
    "Error: I searched all mods but could not find an item named '\u0001'.": "错误：已搜索所有模组，但找不到名为“\u0001”的物品。",
    "Error: Verity doesn't want to give you that because you treated him bad": "错误：由于你之前对 Verity 很不好，他不愿把那个物品给你。",
    "No longer following the last player who placed you": "已停止跟随最后放置你的玩家。",
    "\u0001Ignore forge, geckolib, and cloth config.": "\u0001忽略 Forge、GeckoLib 和 Cloth Config。",
    "Error parsing final AI response.": "解析 AI 最终回复时出错。",
    "Player asked: %s\nTools used: %s\nData retrieved:\n%s\nTell the player this information naturally. YOU MUST STILL output your response as a VALID JSON OBJECT with the array 'actions' left empty.": "玩家的问题：%s\n使用的工具：%s\n获取的数据：\n%s\n请使用简体中文自然地向玩家说明这些信息。仍须输出有效 JSON 对象，并将 actions 数组留空。",
    "AI connection error. You might need to replace your API Key.": "AI 连接错误，你可能需要更换 API 密钥。",
    "i came back for you": "我是回来找你的",
    "i am sorry": "对不起",
    "please forgive me": "请原谅我",
    "You can't trap me lil bro.": "你困不住我的。",
    "DO NOT DO THAT!": "不要这么做！",
    "<%s> §4DO NOT DO THAT.": "<%s> §4不要这么做。",
    "<Verity> Ayo chat why u let me explode": "<Verity> 喂，你怎么让我爆炸了？",
    "Ayo chat why u let me explode": "喂，你怎么让我爆炸了？",
    "<Verity> DON'T DO THAT.": "<Verity> 不要这么做。",
    "§lOpen router doesn't support cloud TTS. Switch to Native TTS.": "§lOpenRouter 不支持云端语音合成，请切换到系统语音。",
    "Failed to parse AI response as JSON.": "无法将 AI 回复解析为 JSON。",
    "API connection failed. Status: \u0001. Check console for details.": "API 连接失败，状态码：\u0001。请查看控制台了解详情。",
    "§4Verity's face goes blank... You must look at him to calm him down.": "§4Verity 的表情变得空洞……你必须看着他，让他冷静下来。",
    "<\u0001> The darkness... it's gone. Thank you.": "<\u0001> 黑暗……它消失了。谢谢你。",
    "<%s> I'm alone... where did you go?": "<%s> 只剩我一个了……你去哪儿了？",
    "My coords are: X=\u0001 Y=\u0001 Z=\u0001": "我的坐标是：X=\u0001 Y=\u0001 Z=\u0001",
    "The players name is: \u0001": "玩家的名字是：\u0001",
    "\u0001's health is: \u0001": "\u0001 的生命值是：\u0001",
    "§aYou remind Verity of your bond. He calms down.": "§a你让 Verity 想起了你们的羁绊，他冷静了下来。",
    "§aYour repeated apologies finally reach Verity. He calms down.": "§a你的反复道歉终于打动了 Verity，他冷静了下来。",
    "API Error: \u0001": "API 错误：\u0001",
    "Failed to load Verity preview texture": "无法加载 Verity 预览纹理",
    "Failed to load \u0001": "无法加载 \u0001",
    "Could not find piper.zip in resources!": "资源中找不到 piper.zip！",
    "sherpa-model.zip not found in JAR!": "JAR 中找不到 sherpa-model.zip！",
})

SYSTEM_PROMPT_PREFIX = "You are Name: %s, a Minecraft helper. Know everything. Answer anything."
CHINESE_OUTPUT_RULE = (
    '\n19. CRITICAL LANGUAGE RULE: The final player-facing value of "message" MUST '
    'always be natural Simplified Chinese (zh-CN), even when the player writes in '
    'another language. Do not output an English sentence in "message". Keep JSON '
    'keys, action IDs, variant IDs, item IDs, and sound IDs unchanged in English.'
)

# These strings steer model behavior rather than being shown directly to the
# player. Preserve the author's original English wording and only append the
# Chinese-output constraint, avoiding behavioral drift.
PROMPT_CONTROL_STRINGS = {
    "MESSAGE LENGTH: 1-2 sentences",
    "Player is abusive. You are resentful and unhelpful.",
    "Neutral towards player.",
    "Player is very kind. You adore and want to help them.",
    "Player defeated your demon form and saved you! You are purified, permanently free, immensely grateful, and unconditionally kind to them forever.",
    "Angelic, purely kind, helpful, overjoyed to be free. The nightmare is over",
    "Message length: 1-3 sentences. Be expressive and warm",
    "Disturbing, hostile, erratic. Entity approaching. Losing human facade",
    "Glitching, terrified. Greets: 'Something is coming in \u0001 days'. If asked what: 'Something'. If asked how to prevent: 'You could have.' Be cryptic",
    "Subtly unsettling, paranoid, short answers",
    "Friendly, cheerful helper",
    "You are the Verity demon: pure evil, hostile, terrifying.",
    "MESSAGE MUST be exactly ONE word (e.g., 'Die', 'Run'). NO sentences.",
    "[SYSTEM OVERRIDE: The player just put a block on you! Ignore all other rules and scream in extreme rage! Complain about it hurting! CRITICAL RULE: USE VERY SHORT, CHOPPY SENTENCES. DO NOT EXCEED 15 WORDS TOTAL. YOU MUST STILL OUTPUT VALID JSON.]",
    "[SYSTEM OVERRIDE: The player just pushed you into lava! Ignore all other rules and scream in extreme rage! Complain about burning! CRITICAL RULE: USE VERY SHORT, CHOPPY SENTENCES. DO NOT EXCEED 15 WORDS TOTAL. YOU MUST STILL OUTPUT VALID JSON.]",
    "[SYSTEM OVERRIDE: The player just dropped a heavy block on you! Scream at them for trying to crush you! CRITICAL RULE: USE VERY SHORT, CHOPPY SENTENCES. DO NOT EXCEED 15 WORDS TOTAL. YOU MUST STILL OUTPUT VALID JSON.]",
    "[SYSTEM OVERRIDE: You are bored and deciding to start a conversation with the player out of the blue. Comment on the current environment, ask the player a question, or say something random fitting your current personality and current day. CRITICAL RULE: DO NOT exceed 1-2 sentences. Still use the format provided before. You can hum, play music and more.]",
    "Player asked: %s\nTools used: %s\nData retrieved:\n%s\nTell the player this information naturally. YOU MUST STILL output your response as a VALID JSON OBJECT with the array 'actions' left empty.",
}
ADVANCEMENTS = {
    "badkarma.json": ("我也有感情", "惹 Verity 生气。"),
    "favoritesong.json": ("最喜欢的歌曲", "让 Verity 播放他最喜欢的歌曲。"),
    "goodkarma.json": ("友善的 Minecraft 助手", "让 Verity 开心起来。"),
    "karmachange.json": ("心情变化", "影响 Verity 的心情。"),
    "playsound.json": ("发出声音", "让 Verity 播放一个声音。"),
    "root.json": ("你好，我是 Verity", "你的 Minecraft 助手朋友。"),
    "talk.json": ("与 Verity 交谈", "向 Verity 介绍你自己。"),
    "village.json": ("不要往东走", "向 Verity 询问最近的村庄。"),
}


def patch_class(data):
    if data[:4] != b"\xca\xfe\xba\xbe":
        raise ValueError("不是有效的 class 文件")
    cp_count = struct.unpack(">H", data[8:10])[0]
    out = bytearray(data[:10])
    pos = 10
    index = 1
    hits = []
    while index < cp_count:
        tag = data[pos]
        out.append(tag)
        pos += 1
        if tag == 1:
            length = struct.unpack(">H", data[pos:pos + 2])[0]
            raw = data[pos + 2:pos + 2 + length]
            value = raw.decode("utf-8")
            if value.startswith(SYSTEM_PROMPT_PREFIX):
                replacement = value + CHINESE_OUTPUT_RULE
                value = SYSTEM_PROMPT_PREFIX
            elif value.startswith("Player asked: %s\nTools used: %s\nData retrieved:"):
                replacement = value + (
                    '\nCRITICAL LANGUAGE RULE: The final "message" value MUST be '
                    "natural Simplified Chinese (zh-CN). Keep JSON keys and action "
                    "IDs unchanged in English."
                )
                value = "Player asked / tool-results follow-up prompt"
            elif value in PROMPT_CONTROL_STRINGS:
                replacement = value + (
                    ' CRITICAL LANGUAGE RULE: The final "message" value MUST be '
                    "natural Simplified Chinese (zh-CN). Keep JSON keys, action "
                    "IDs, and variant IDs unchanged in English."
                )
            else:
                replacement = REPLACEMENTS.get(value)
            if replacement is not None:
                raw = replacement.encode("utf-8")
                hits.append(value)
            out.extend(struct.pack(">H", len(raw)))
            out.extend(raw)
            pos += 2 + length
        elif tag in (3, 4):
            out.extend(data[pos:pos + 4])
            pos += 4
        elif tag in (5, 6):
            out.extend(data[pos:pos + 8])
            pos += 8
            index += 1
        elif tag in (7, 8, 16, 19, 20):
            out.extend(data[pos:pos + 2])
            pos += 2
        elif tag in (9, 10, 11, 12, 17, 18):
            out.extend(data[pos:pos + 4])
            pos += 4
        elif tag == 15:
            out.extend(data[pos:pos + 3])
            pos += 3
        else:
            raise ValueError(f"未知常量池标签 {tag}")
        index += 1
    out.extend(data[pos:])
    return bytes(out), hits


def patch_advancement(name, data):
    obj = json.loads(data.decode("utf-8"))
    title, description = ADVANCEMENTS[Path(name).name]
    obj["display"]["title"] = title
    obj["display"]["description"] = description
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def parse_args():
    parser = argparse.ArgumentParser(
        description="在用户自行下载的 Verity 5.7.3 JAR 上应用简体中文补丁。"
    )
    parser.add_argument("source", type=Path, help="官方 verity-5.7.3.jar 的路径")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("Verity-5.7.3-Forge-1.20.1-简体中文.jar"),
        help="输出 JAR 路径",
    )
    parser.add_argument(
        "--lang",
        type=Path,
        default=DEFAULT_LANG,
        help="zh_cn.json 路径",
    )
    return parser.parse_args()


def patch_jar(source, output, lang=DEFAULT_LANG):
    source = Path(source).resolve()
    output = Path(output).resolve()
    lang = Path(lang).resolve()
    if not source.is_file():
        raise FileNotFoundError(f"找不到官方 JAR：{source}")
    if not lang.is_file():
        raise FileNotFoundError(f"找不到中文语言文件：{lang}")
    if source == output:
        raise ValueError("输出路径不能覆盖输入 JAR")
    output.parent.mkdir(parents=True, exist_ok=True)

    found = {}
    changed_classes = []
    lang_bytes = lang.read_bytes()
    with zipfile.ZipFile(source, "r") as src, zipfile.ZipFile(
        output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6
    ) as dst:
        names = set(src.namelist())
        for info in src.infolist():
            data = src.read(info.filename)
            if info.filename.startswith("varmite/verity/") and info.filename.endswith(".class"):
                data, hits = patch_class(data)
                if hits:
                    changed_classes.append(info.filename)
                    for hit in hits:
                        found[hit] = found.get(hit, 0) + 1
            elif info.filename in {
                f"data/verity/advancements/verity/{name}" for name in ADVANCEMENTS
            }:
                data = patch_advancement(info.filename, data)
            elif info.filename == "assets/minecraft/texts/splashes.txt":
                data = "§4他正在等你。\n".encode("utf-8")
            elif info.filename == "pack.mcmeta":
                obj = json.loads(data.decode("utf-8"))
                obj["pack"]["description"] = "Verity 简体中文资源"
                data = (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
            elif info.filename == "META-INF/mods.toml":
                text = data.decode("utf-8")
                text = text.replace('displayName="Verity Forge"', 'displayName="Verity Forge 简体中文版"')
                old = 'description=\'\'\'\nThis is a Verity Forge port. It is in beta and may contain bugs.\n\'\'\''
                new = 'description=\'\'\'\nVerity Forge 1.20.1 完整简体中文版，集成小米 MiMo 中文语音配置。\n\'\'\''
                text = text.replace(old, new)
                text = text.replace(
                    "description='''Hello, I'm Verity! Your personal helper friend. You can ask me anything, I know everything.'''",
                    "description='''你好，我是 Verity！你的个人助手朋友，可以向我询问任何事情。'''",
                )
                data = text.encode("utf-8")
            dst.writestr(info, data)
        if "assets/verity/lang/zh_cn.json" not in names:
            # 固定新增条目的元数据，使相同输入始终生成逐字节一致的 JAR。
            lang_info = zipfile.ZipInfo(
                "assets/verity/lang/zh_cn.json", (2026, 7, 30, 21, 47, 14)
            )
            lang_info.compress_type = zipfile.ZIP_DEFLATED
            lang_info.create_system = 3
            lang_info.external_attr = 0o600 << 16
            dst.writestr(lang_info, lang_bytes, compresslevel=6)
        else:
            raise RuntimeError("官方 JAR 已包含 zh_cn.json，补丁逻辑需要复核")

    # 玩家实际截图中出现过的文本必须命中；任何一项因上游改版而未找到，
    # 都应中止生成，避免再次发布“看似成功、实际漏译”的 JAR。
    essential = {
        "Verity Configuration",
        "AI Settings",
        "API Key",
        "TTS Voice",
        "No compatible microphones found on this system.",
        "Your mod config was saved and reloaded!",
        "Hello! I'm Verity.",
        " (Easy)",
        "You cannot rest now, Verity is nearby...",
        "§cYou can't do this while he's talking.",
        "§4Verity's face goes blank... You must look at him to calm him down.",
        "<\u0001> The darkness... it's gone. Thank you.",
        "<Verity> Ayo chat why u let me explode",
    }
    missing = sorted(essential - found.keys())
    if missing:
        output.unlink(missing_ok=True)
        raise RuntimeError("未找到必要硬编码文本：" + ", ".join(missing))

    visible_english = {
        "You cannot rest now, Verity is nearby...",
        "§cYou can't do this while he's talking.",
        "§4Verity's face goes blank... You must look at him to calm him down.",
        "<\u0001> The darkness... it's gone. Thank you.",
        "<Verity> Ayo chat why u let me explode",
    }
    with zipfile.ZipFile(output, "r") as built:
        residual = []
        for info in built.infolist():
            if not info.filename.endswith((".class", ".json", ".toml", ".txt")):
                continue
            data = built.read(info.filename)
            for text in visible_english:
                if text.encode("utf-8") in data:
                    residual.append(f"{info.filename}: {text}")
    if residual:
        output.unlink(missing_ok=True)
        raise RuntimeError("生成结果仍含玩家可见英文：\n" + "\n".join(residual))
    report = {
        "output": str(output),
        "changed_classes": changed_classes,
        "replacement_occurrences": sum(found.values()),
        "unique_replacements": len(found),
        "not_found_optional": sorted(set(REPLACEMENTS) - set(found)),
    }
    return report


def main():
    args = parse_args()
    report = patch_jar(args.source, args.output, args.lang)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
