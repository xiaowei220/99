# AI 动画生成器 (AI Animation Generator)

基于 Manim 的 AI 驱动动画生成工具。输入文字描述或上传图片，自动生成精美的数学/科学动画。

## ✨ 功能特色

- 📝 **文字描述生成动画**：用自然语言描述你想要的动画，AI 自动生成 Manim 代码
- 🖼️ **图片参考上传**：上传参考图片帮助 AI 理解你的需求
- 🎬 **预设动画模板**：内置多种动画模板，无需 API 即可使用
- ✏️ **代码编辑器**：可视化编辑生成的 Manim 代码
- 🎥 **一键渲染**：选择质量（480p-4K）直接渲染为视频
- 🔑 **多 API 支持**：支持 Anthropic Claude 和 OpenAI

## 📦 安装

### 1. 环境要求

- Python 3.8 或更高版本
- Windows / macOS / Linux

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

依赖包括：
- `manim` - 数学动画引擎
- `Pillow` - 图片处理
- `anthropic` - Anthropic Claude API（可选）
- `openai` - OpenAI API（可选）

### 3. 启动应用

```bash
python main.py
```

首次启动会自动检查依赖，缺失的包会提示安装。

## 🚀 快速开始

### 方式一：使用预设模板（无需 API，最快捷）

1. 启动应用后，点击左侧 **「🎬 预设模板」** 标签页
2. 选择一个模板，代码会自动加载到右侧
3. 点击 **「🎬 渲染动画」** 生成视频
4. 点击 **「▶ 播放视频」** 观看动画

### 方式二：使用免费 AI 生成动画（推荐）

1. 点击菜单栏 **设置 → API 设置**
2. 选择一个**免费**提供商：

| 提供商 | 费用 | 说明 |
|--------|------|------|
| 🆓 **智谱 GLM-4-Flash** | 完全免费 | OpenAI 兼容，支持视觉 |
| 🎁 **DeepSeek** | 注册送 500万 tokens | 代码能力极强，推荐 |
| 🎁 **硅基流动 SiliconFlow** | 注册送免费额度 | 模型选择多 |
| 🖥️ **Ollama 本地** | 完全免费 | 本地运行，无需联网 |

3. 输入 API 密钥（去对应网站注册获取）
4. 在 **「📝 文字输入」** 标签页描述你想要的动画
5. 点击 **「✨ 生成动画代码」** → **「🎬 渲染动画」**

### 获取免费 API 密钥

| 提供商 | 注册地址 |
|--------|----------|
| 智谱 GLM | https://open.bigmodel.cn/usercenter/apikeys |
| DeepSeek | https://platform.deepseek.com/api_keys |
| 硅基流动 | https://cloud.siliconflow.cn/account/ak |
| Ollama | https://ollama.com/download （本地安装，无需密钥）|

> 💡 **推荐顺序**：智谱 GLM-4-Flash（完全免费） > DeepSeek（送额度，代码能力强） > Ollama 本地（无需任何注册）

## 📂 项目结构

```
work/
├── main.py              # 主入口
├── config_manager.py    # 配置管理器
├── ai_client.py         # AI API 客户端
├── animation_engine.py  # 动画引擎
├── gui_app.py           # GUI 界面
├── presets.py           # 预设动画模板
├── requirements.txt     # Python 依赖
└── README.md            # 说明文档
```

## 💡 描述动画的技巧

为了让 AI 生成更好的动画，描述时请包含：

1. **场景对象**：有哪些图形、文字、公式
2. **动画顺序**：先出现什么，再变化什么
3. **视觉效果**：颜色、大小、位置变化
4. **数学内容**：具体的公式或几何关系

### 示例描述

```
画一个蓝色的圆在屏幕中央，然后用 Write 动画显示公式 E=mc² 在圆的上方。
接着圆逐渐变成正方形，颜色从蓝色变成红色。最后所有元素淡出，
显示"感谢观看"的文字。
```

## 🎨 内置预设模板

| 模板名称 | 分类 | 说明 |
|---------|------|------|
| 圆形变方形 | 形状变换 | 展示形状平滑变换 |
| 勾股定理演示 | 数学 | 几何证明 a²+b²=c² |
| 傅里叶级数可视化 | 数学 | 正弦波叠加形成方波 |
| 文字动画演示 | 文字特效 | 各种文字动画效果 |
| 图表动画 | 数据可视化 | 柱状图数据展示 |
| 微积分 - 导数可视化 | 数学 | 割线趋近切线过程 |

## 🔧 命令行渲染

生成的代码也可以直接用 manim 命令渲染：

```bash
# 保存代码为 my_scene.py，然后运行：
manim -pql my_scene.py GeneratedScene

# 高质量渲染：
manim -pqh my_scene.py GeneratedScene
```

选项：
- `-ql`: 低质量 480p
- `-qm`: 中等质量 720p
- `-qh`: 高质量 1080p
- `-qk`: 4K 质量
- `-p`: 渲染后自动播放

## ❓ 常见问题

**Q: Manim 安装失败？**
A: 确保已安装 FFmpeg。Windows 用户可以下载 FFmpeg 并添加到 PATH，或使用 `choco install ffmpeg`。

**Q: 生成代码有错误？**
A: 可以在右侧代码编辑器中手动修改代码，修正后再次渲染。

**Q: 渲染很慢？**
A: 可以先用低质量 (480p) 快速预览，确认效果后再用高质量渲染。

## 📄 许可证

MIT License
