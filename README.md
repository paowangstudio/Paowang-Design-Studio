# Paowang Design Studio

> 面向电商设计师的 Windows 本地三合一工作台：**AI 抠图、PSD / PSB 批量导图、AI 高清放大**。

[![Windows](https://img.shields.io/badge/Windows-10%20%2F%2011-0078D4?logo=windows)](https://github.com/paowangstudio/Paowang-Design-Studio/releases)
[![Release](https://img.shields.io/github/v/release/paowangstudio/Paowang-Design-Studio)](https://github.com/paowangstudio/Paowang-Design-Studio/releases/latest)
[![License](https://img.shields.io/github/license/paowangstudio/Paowang-Design-Studio)](LICENSE)

Paowang Design Studio 把三款常用图片工具放在一个清晰的启动界面中。启动器会自动寻找软件位置、显示安装状态，并避免重复打开同一个程序。所有图片均在本机处理，不会上传服务器。

## 直接下载

[![下载 Windows 便携版](https://img.shields.io/badge/下载-Windows_便携版-2563EB?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/paowangstudio/Paowang-Design-Studio/releases/download/v1.3.0/Paowang-Design-Studio-v1.3-20261204.zip)
[![查看全部版本](https://img.shields.io/badge/查看-全部版本-6B7280?style=for-the-badge&logo=github&logoColor=white)](https://github.com/paowangstudio/Paowang-Design-Studio/releases)

| 下载内容 | 版本 / 大小 | 下载地址 |
| --- | --- | --- |
| **Paowang Design Studio Windows 便携版** | v1.3.0，约 21 MB | **[直接下载 ZIP](https://github.com/paowangstudio/Paowang-Design-Studio/releases/download/v1.3.0/Paowang-Design-Studio-v1.3-20261204.zip)** |
| 历史版本与更新说明 | GitHub Releases | [打开下载页面](https://github.com/paowangstudio/Paowang-Design-Studio/releases) |

下载后请**完整解压**，不要直接在 ZIP 压缩包里运行。

## 图解使用说明

```mermaid
flowchart LR
    A[1. 下载 ZIP] --> B[2. 完整解压]
    B --> C[3. 打开 Paowang Design Studio.exe]
    C --> D{工具显示已安装？}
    D -- 是 --> E[4. 点击打开工具]
    D -- 否 --> F[点击右下角设置]
    F --> G[选择对应程序路径]
    G --> E
```

### 第 1 步：下载并完整解压

点击上方蓝色 **“下载 Windows 便携版”**，下载完成后先解压整个 ZIP。不要在压缩包预览窗口里直接双击 EXE。

### 第 2 步：打开三合一工作台

![三合一工具主界面](assets/paowang-design-studio.png)

三款工具拼在同一个启动界面中；点击相应卡片会打开独立工具，三个工具仍分别运行，互不影响。

- 左侧蓝色卡片：**专业 AI 抠图**，处理产品、毛发、透明材质与硬边。
- 中间紫色卡片：**PSD / PSB 导图**，处理主副图、画板、图层组和高级 A+。
- 右侧青色卡片：**AI 高清放大**，使用 Upscayl 修复并放大图片。
- 卡片显示绿色 **“已安装”** 后，直接点击 **“打开工具”**。

### 第 3 步：首次使用时检查路径

如果卡片显示“未找到”，点击主界面右下角 **“设置”**。每一项右侧显示绿色“可用”后，点击 **“保存并关闭”**。

![工具路径设置界面](assets/settings-guide.png)

一般只需设置一次。以后即使从桌面或任务栏启动，工作台也会读取已经保存的路径。

## 三款工具

| 工具入口 | 主要用途 | 特点 | 运行要求 |
| --- | --- | --- | --- |
| **[专业 AI 抠图](https://github.com/paowangstudio/Professional-AI-Background-Remover)** | 产品、毛发、透明材质和硬边抠图 | 透明 PNG、批量处理、边缘优化、CUDA 加速 | 完整抠图程序与模型；推荐 NVIDIA 显卡 |
| **[PSD / PSB 导图](https://github.com/paowangstudio/KeyShot-PSD-to-PNG)** | 电商主副图、画板、图层组和高级 A+ 批量导出 | 支持超大 PSB、自动保存到项目 `01- 图片`、完成效果图 | Adobe Photoshop |
| **[AI 高清放大（Upscayl）](https://github.com/upscayl/upscayl)** | 模糊图修复、细节增强、2× / 4× 放大 | 适合产品图与设计素材 | 本机安装 Upscayl |

### 关于抠图模型

GitHub 中的 21 MB 下载包是轻量启动器，不包含约 2 GB 的 AI 抠图模型。模型体积超过 GitHub 普通仓库的文件限制，需要单独使用“专业 AI 抠图完整版”文件夹。启动器本身不会重复下载模型，也不会占用 C 盘保存模型。

## 推荐目录

```text
D:\炮王电商设计工具\
├─ 程序\
│  ├─ 炮王电商设计工具箱\
│  │  └─ Paowang Design Studio.exe
│  ├─ 炮王专业抠图\
│  │  ├─ app.py
│  │  ├─ runtime\
│  │  └─ models\
│  └─ PSD一键转PNG工具\
│     └─ PSDTool.exe
└─ 启动 Paowang Design Studio.vbs
```

也可以放在其他盘。启动器会自动查找便携目录、D 盘标准目录和 Upscayl 默认安装目录，也支持用户在设置中指定路径。

## 使用步骤

1. 双击 `Paowang Design Studio.exe` 或根目录启动脚本。
2. 查看三张工具卡片的状态，绿色“已安装”表示路径有效。
3. 点击对应卡片的启动按钮。
4. 如果显示“未找到”，点击右下角 **设置**，分别选择程序位置。
5. 保存设置后重新点击启动按钮。

启动器检测到软件已经运行时，会切换到现有窗口，不会重复启动多个实例。

## 路径设置

设置页面可单独指定：

- 抠图运行环境 `pythonw.exe`
- 抠图主程序 `app.py`
- PSD 导图程序 `PSDTool.exe`
- 高清放大程序 `Upscayl.exe`

设置只保存在本机 `toolbox-settings.json` 中，该文件不会提交到 GitHub。

## 常见问题

### 同事电脑显示“未安装”

通常是只复制了启动器，没有复制对应工具。点击“设置”重新选择实际位置；专业抠图必须保留完整的 `runtime` 和 `models` 文件夹。

### 抠图只能使用 CPU

确认 NVIDIA 驱动、CUDA 依赖和抠图完整版文件夹完整。启动器会为抠图进程补充 CUDA DLL 路径，但不会修改系统全局 PATH。

### PSD 导图无法启动或导出

确认 `PSDTool.exe` 所在目录完整，并确保本机安装 Adobe Photoshop。大型 PSB 首次打开可能需要较长时间。

### 高清放大按钮不可用

先安装 [Upscayl](https://github.com/upscayl/upscayl)，再在设置中选择 `Upscayl.exe`。

### 能否只复制一个 EXE 给同事

启动器只负责统一入口。三个工具的程序、运行库和模型仍需保留，推荐复制整个工具目录。

## 隐私与安全

- 图片和 PSD / PSB 文件只在本机处理。
- 启动器不上传文件，不包含联网登录功能。
- 自定义路径只保存在本机设置文件。
- 源码不包含 AI 模型、Adobe Photoshop或 Upscayl 安装文件。

## 源码运行

需要 Python 3.10+：

```powershell
pip install customtkinter pillow psutil
python app.py
```

运行内置检查：

```powershell
python app.py --selftest
```

## v1.3.0 更新内容

- 品牌名称更新为 Paowang Design Studio。
- 自动识别便携目录和 D 盘标准工具目录。
- 修复移动盘符后路径失效问题。
- 检测软件是否已经运行，避免重复启动。
- 为专业抠图补充 CUDA 运行依赖路径。
- 提供四项独立路径设置和安装状态检查。

## 相关项目

- [PSD / PSB 批量导图工具](https://github.com/paowangstudio/KeyShot-PSD-to-PNG)
- [专业 AI 抠图](https://github.com/paowangstudio/Professional-AI-Background-Remover)
- [Upscayl](https://github.com/upscayl/upscayl)

## 许可证

[MIT License](LICENSE)

Copyright © 2026 Paowang Design Studio
