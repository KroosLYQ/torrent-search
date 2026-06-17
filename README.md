# 🎬 Torrent Search

> **✨ 在线演示 & 使用说明：https://KroosLYQ.github.io/torrent-search**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.7+](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://www.python.org/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Online-brightgreen)](https://KroosLYQ.github.io/torrent-search)

**BT 资源搜索工具** - 多源聚合搜索，快速获取影视磁力链接。

---

## 🚀 在线体验

👉 **https://KroosLYQ.github.io/torrent-search**

直接在浏览器查看完整使用说明页面（包含交互示例、参数说明、搜索源介绍等）。

---

## 快速开始

```bash
# 克隆项目
git clone https://github.com/KroosLYQ/torrent-search.git
cd torrent-search

# 安装依赖 (可选)
pip3 install requests

# 直接运行
python3 torrent_search.py "Sicario 2015" --quality 1080p
```

## 功能特点

- 🔍 多源聚合搜索（ApiBay · 1337x · BTDIG）
- 🎯 画质精准过滤（4K / 1080p / 720p / 480p）
- 🧲 磁力链接直出，附带 5 个 Tracker
- 📊 智能按做种数排序
- ⚡ 零配置，Python 3 即刻运行

## 命令行参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `query` | 搜索关键词（建议英文） | 必填 |
| `--quality` / `-q` | 画质：4K / 1080p / 720p / 480p / all | all |
| `--limit` / `-l` | 结果数量上限 | 10 |
| `--magnet-only` / `-m` | 仅输出磁力链接 | 关闭 |

## 项目结构

```
torrent-search/
├── torrent_search.py   # 主脚本
├── requirements.txt    # 依赖
├── LICENSE             # MIT 协议
├── README.md           # 本文件
└── docs/
    └── index.html     # 在线使用说明页面 (GitHub Pages)
```

## 使用示例

```bash
# 基本搜索
python3 torrent_search.py "The Wire"

# 1080p 画质，限制5条
python3 torrent_search.py "Dune 2024" -q 1080p -l 5

# 仅输出磁力链接
python3 torrent_search.py "Blade Runner 2049" -q 4K -m
```

## 免责声明

本工具仅供学习交流使用，请勿用于任何商业或非法用途。下载版权内容请遵守当地法律法规。

---

**MIT License** · OpenClaw Team · 2026
