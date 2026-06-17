# 🎬 Torrent Search

BT 资源搜索工具，支持从多个 BT 站搜索影视资源，返回磁力链接。

## 功能特点

- 🔍 支持多搜索源（ApiBay、1337x、BTDIG）
- 🎥 自动识别画质（4K / 1080p / 720p / 480p）
- 📊 按做种人数排序，做种越多越稳定
- 🔗 直接返回磁力链接，可复制到 qBittorrent / 迅雷等下载

## 安装

```bash
git clone https://github.com/YOUR_USERNAME/torrent-search.git
cd torrent-search
pip install -r requirements.txt
chmod +x torrent_search.py
```

## 使用方法

```bash
# 基本搜索
python3 torrent_search.py "电影名称"

# 指定画质
python3 torrent_search.py "Sicario 2015" --quality 1080p

# 指定数量
python3 torrent_search.py "The Wire" --limit 20

# 仅输出磁力链接（方便复制）
python3 torrent_search.py "Blade Runner 2049" -m

# 组合使用
python3 torrent_search.py "Dune 2024" --quality 4K --limit 5 -m
```

## 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `query` | 搜索关键词（建议英文） | 必填 |
| `--quality`, `-q` | 画质过滤：4K / 1080p / 720p / 480p / all | all |
| `--limit`, `-l` | 返回结果数量 | 10 |
| `--magnet-only`, `-m` | 仅输出磁力链接 | False |
| `--debug` | 显示调试信息 | False |

## 搜索源

| 源 | 优先级 | 说明 |
|----|--------|------|
| ApiBay | ⭐ 优先 | PirateBay 官方 JSON API，最稳定 |
| 1337x | 备选 | 资源丰富，更新快 |
| BTDIG | 备选 | 基于 DHT 网络，覆盖广 |

## 依赖

- Python 3.7+
- `requests`（可选，无则自动使用 urllib）

## 免责声明

本工具仅供学习交流使用，请勿用于任何商业或非法用途。下载版权内容请遵守当地法律法规。
