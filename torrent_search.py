#!/usr/bin/env python3
"""
torrent_search.py - BT 资源搜索工具

支持从多个 BT 站搜索影视资源，返回磁力链接。
考虑国内网络环境，优先使用可访问的搜索源。

用法:
    python3 torrent_search.py "电影名称" [--quality 4K/1080p/720p] [--limit 10]
    python3 torrent_search.py "Sicario 2015" --quality 1080p --limit 5

作者: OpenClaw Team
"""

import argparse
import html
import re
import sys
import json
import urllib.parse
from datetime import datetime

# 尝试导入 requests，如果不可用则使用 urllib
try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False
    import urllib.request
    import urllib.error
    import ssl


def _http_get(url, headers=None, timeout=15):
    """统一 HTTP GET 请求 (兼容 requests / urllib)"""
    default_headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/json,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }
    if headers:
        default_headers.update(headers)

    if HAS_REQUESTS:
        resp = requests.get(url, headers=default_headers, timeout=timeout,
                            allow_redirects=True)
        resp.raise_for_status()
        return resp.text
    else:
        req = urllib.request.Request(url, headers=default_headers)
        # 忽略 SSL 验证（某些镜像证书可能有问题）
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        resp = urllib.request.urlopen(req, timeout=timeout, context=ctx)
        return resp.read().decode('utf-8', errors='ignore')


# ------------------------------------------------------------
# 工具函数
# ------------------------------------------------------------

def detect_quality(title: str) -> str:
    """从标题检测画质"""
    t = title.upper()
    if '4K' in t or '2160P' in t or 'UHD' in t:
        return '4K'
    elif '1080P' in t or '1080' in t:
        return '1080p'
    elif '720P' in t or '720' in t:
        return '720p'
    elif '480P' in t:
        return '480p'
    return 'Unknown'


def human_size(size_bytes) -> str:
    """将字节数转为可读大小"""
    try:
        b = int(size_bytes)
    except (ValueError, TypeError):
        return "N/A"
    if b <= 0:
        return "N/A"
    for unit in ('B', 'KB', 'MB', 'GB', 'TB'):
        if b < 1024:
            return f"{b:.1f} {unit}"
        b /= 1024
    return f"{b:.1f} PB"


def make_magnet(info_hash: str, name: str = "") -> str:
    """根据 info_hash 构造磁力链接"""
    magnet = f"magnet:?xt=urn:btih:{info_hash}"
    if name:
        magnet += f"&dn={urllib.parse.quote(name)}"
    # 添加常用 tracker
    trackers = [
        "udp://tracker.opentrackr.org:1337/announce",
        "udp://open.stealth.si:80/announce",
        "udp://tracker.torrent.eu.org:451/announce",
        "udp://tracker.bittor.pw:1337/announce",
        "udp://tracker.openbittorrent.com:6969/announce",
    ]
    for tr in trackers:
        magnet += f"&tr={urllib.parse.quote(tr)}"
    return magnet


# ------------------------------------------------------------
# 搜索源
# ------------------------------------------------------------

class TorrentSource:
    """BT 搜索源基类"""
    name = "base"

    def search(self, query: str, limit: int = 10) -> list:
        raise NotImplementedError


class ApiBaySource(TorrentSource):
    """
    ApiBay - PirateBay 官方 JSON API 代理
    优点: 返回结构化 JSON，稳定可靠，无需解析 HTML
    """
    name = "ApiBay"
    base_url = "https://apibay.org"

    def search(self, query: str, limit: int = 10) -> list:
        results = []
        try:
            url = f"{self.base_url}/q.php?q={urllib.parse.quote(query)}&cat=0"
            raw = _http_get(url)
            data = json.loads(raw)

            if not data or (len(data) == 1 and data[0].get('name') == 'No results returned'):
                return []

            for item in data:
                name = item.get('name', '')
                info_hash = item.get('info_hash', '')
                seeders = int(item.get('seeders', 0))
                leechers = int(item.get('leechers', 0))
                size_bytes = int(item.get('size', 0))

                if not name or not info_hash:
                    continue

                results.append({
                    'title': name,
                    'size': human_size(size_bytes),
                    'size_bytes': size_bytes,
                    'seeders': seeders,
                    'leechers': leechers,
                    'magnet': make_magnet(info_hash, name),
                    'quality': detect_quality(name),
                    'source': self.name,
                })

        except Exception as e:
            print(f"[{self.name}] 搜索失败: {e}", file=sys.stderr)

        return results


class LeetxSource(TorrentSource):
    """
    1337x.to 搜索源
    优点: 资源丰富，更新快
    缺点: 需要 HTML 解析，可能需要 Cloudflare 验证
    """
    name = "1337x"
    mirrors = [
        "https://1337x.to",
        "https://1337x.st",
        "https://1337xx.to",
    ]

    def search(self, query: str, limit: int = 10) -> list:
        results = []

        for mirror in self.mirrors:
            try:
                search_url = f"{mirror}/search/{urllib.parse.quote(query)}/1/"
                html_content = _http_get(search_url, timeout=10)

                # 提取种子详情页链接和标题
                pattern = r'<a href="(/torrent/\d+/[^"]+)"[^>]*>([^<]+)</a>'
                matches = re.findall(pattern, html_content)

                for link, title in matches[:limit]:
                    title = html.unescape(title.strip())
                    if not title or len(title) < 5:
                        continue

                    results.append({
                        'title': title,
                        'size': 'N/A',
                        'size_bytes': 0,
                        'seeders': 0,
                        'leechers': 0,
                        'magnet': '',
                        'quality': detect_quality(title),
                        'source': self.name,
                    })

                if results:
                    break

            except Exception:
                continue

        return results


class BtDigSource(TorrentSource):
    """
    BTDIG - DHT 搜索引擎
    优点: 基于 DHT 网络，资源覆盖广，不依赖 tracker
    """
    name = "BTDIG"
    base_url = "https://btdig.com"

    def search(self, query: str, limit: int = 10) -> list:
        results = []
        try:
            url = f"{self.base_url}/search?q={urllib.parse.quote(query)}&p=0&order=0"
            html_content = _http_get(url, timeout=10)

            # 提取结果
            # BTDIG 使用 <div class="one_result"> 包含每条结果
            title_pattern = r'<div class="torrent_name"[^>]*>.*?<a[^>]*>([^<]+)</a>'
            hash_pattern = r'magnet:\?xt=urn:btih:([a-fA-F0-9]+)'

            titles = re.findall(title_pattern, html_content, re.DOTALL)
            hashes = re.findall(hash_pattern, html_content)

            for i, title in enumerate(titles[:limit]):
                title = html.unescape(title.strip())
                info_hash = hashes[i] if i < len(hashes) else ""

                results.append({
                    'title': title,
                    'size': 'N/A',
                    'size_bytes': 0,
                    'seeders': 0,
                    'leechers': 0,
                    'magnet': make_magnet(info_hash, title) if info_hash else '',
                    'quality': detect_quality(title),
                    'source': self.name,
                })

        except Exception as e:
            print(f"[{self.name}] 搜索失败: {e}", file=sys.stderr)

        return results


# ------------------------------------------------------------
# 搜索管理器
# ------------------------------------------------------------

class TorrentSearchManager:
    """管理多个搜索源，按优先级调用"""

    def __init__(self):
        self.sources = [
            ApiBaySource(),     # ⭐ 优先: JSON API，最稳定
            LeetxSource(),      # 备选: HTML 解析
            BtDigSource(),      # 备选: DHT 搜索
        ]

    def search(self, query: str, limit: int = 10, quality: str = None) -> list:
        """
        执行搜索

        Args:
            query: 搜索关键词
            limit: 返回结果数量上限
            quality: 画质过滤 (4K/1080p/720p/480p/None)

        Returns:
            搜索结果列表，按做种数降序排列
        """
        all_results = []

        print(f"\n🔍 正在搜索: \"{query}\"", file=sys.stderr)
        if quality:
            print(f"   画质过滤: {quality}", file=sys.stderr)
        print(f"   目标数量: {limit}", file=sys.stderr)
        print("-" * 60, file=sys.stderr)

        for source in self.sources:
            print(f"\n📡 尝试搜索源: {source.name}...", file=sys.stderr)

            try:
                results = source.search(query, limit * 3)
                if results:
                    print(f"   ✅ 获得 {len(results)} 条结果", file=sys.stderr)
                    all_results.extend(results)

                    # 成功获取足够结果后提前退出
                    if len(all_results) >= limit * 2:
                        break
                else:
                    print(f"   ⚠️ 未获得有效结果", file=sys.stderr)

            except Exception as e:
                print(f"   ❌ 搜索出错: {e}", file=sys.stderr)
                continue

        # 去重 (基于标题相似度)
        seen = set()
        unique_results = []
        for r in all_results:
            key = r['title'].lower().strip()
            if key not in seen:
                seen.add(key)
                unique_results.append(r)
        all_results = unique_results

        # 应用画质过滤
        if quality and quality.lower() != 'all':
            q_norm = quality.upper().replace('P', 'p')
            if q_norm == '4K':
                all_results = [r for r in all_results if r['quality'] == '4K']
            else:
                all_results = [r for r in all_results if r['quality'].lower() == q_norm.lower()]

        # 按做种数降序排列 (做种 > 0 的优先, 然后按做种数排序)
        all_results.sort(key=lambda x: (x['seeders'] > 0, x['seeders']), reverse=True)

        return all_results[:limit]


# ------------------------------------------------------------
# 输出格式化
# ------------------------------------------------------------

def format_results_table(results: list) -> str:
    """将搜索结果格式化为表格"""
    if not results:
        return "未找到任何结果"

    lines = []
    sep = "=" * 100

    lines.append(sep)
    lines.append("  🎬 BT 资源搜索结果")
    lines.append(sep)
    lines.append(f"{'#':<4} {'标题':<55} {'大小':<10} {'做种':<6} {'画质':<8} {'来源'}")
    lines.append("-" * 100)

    for i, r in enumerate(results, 1):
        title = r['title']
        if len(title) > 53:
            title = title[:50] + "..."

        line = f"{i:<4} {title:<55} {r['size']:<10} {r['seeders']:<6} {r['quality']:<8} {r['source']}"
        lines.append(line)

    lines.append("-" * 100)
    return "\n".join(lines)


def format_magnet_list(results: list) -> str:
    """仅输出磁力链接列表（便于复制）"""
    lines = []
    lines.append("\n📎 磁力链接列表:")
    lines.append("-" * 80)

    for i, r in enumerate(results, 1):
        magnet = r['magnet']
        if magnet:
            lines.append(f"\n[{i}] {r['title'][:60]}")
            lines.append(f"    做种: {r['seeders']}  大小: {r['size']}  画质: {r['quality']}")
            lines.append(f"    {magnet}")

    if not any(r['magnet'] for r in results):
        lines.append("\n  (未获取到磁力链接)")

    return "\n".join(lines)


# ------------------------------------------------------------
# 主程序
# ------------------------------------------------------------

def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description="""
🎬 BT 资源搜索工具

支持从多个 BT 站搜索影视资源，返回磁力链接。
搜索结果按做种人数排序，做种越多越稳定。

示例:
    python3 torrent_search.py "Sicario 2015"
    python3 torrent_search.py "Game of Thrones S01" --quality 1080p --limit 10
    python3 torrent_search.py "Blade Runner 2049" --quality 4K -m
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
画质选项:
  4K      - 2160p / 4K UHD
  1080p   - 1080p Full HD
  720p    - 720p HD
  480p    - 480p SD
  all     - 不过滤，返回所有画质

注意:
  - 磁力链接复制到下载工具（如 qBittorrent、迅雷）即可下载
  - 做种人数越多，下载速度越快、越稳定
  - 建议使用英文片名搜索，结果更准确
        """
    )

    parser.add_argument('query', nargs='?', help='要搜索的影视名称（建议英文）')
    parser.add_argument('--quality', '-q', choices=['4K', '1080p', '720p', '480p', 'all'],
                        default='all', help='按画质过滤 (默认: all)')
    parser.add_argument('--limit', '-l', type=int, default=10, help='返回结果数量上限 (默认: 10)')
    parser.add_argument('--magnet-only', '-m', action='store_true', help='仅输出磁力链接，方便复制')
    parser.add_argument('--debug', action='store_true', help='显示调试信息')

    return parser.parse_args()


def main():
    """主入口"""
    args = parse_args()

    if not args.query:
        print("❌ 请提供搜索关键词")
        print("   用法: python3 torrent_search.py \"电影名称\" [--quality 1080p] [--limit 10]")
        print("   输入 --help 查看更多帮助")
        sys.exit(1)

    if args.debug:
        print(f"[DEBUG] 查询: {args.query}", file=sys.stderr)
        print(f"[DEBUG] 画质: {args.quality}", file=sys.stderr)
        print(f"[DEBUG] 限制: {args.limit}", file=sys.stderr)
        print(f"[DEBUG] requests 库: {'可用' if HAS_REQUESTS else '不可用 (使用 urllib)'}", file=sys.stderr)

    manager = TorrentSearchManager()
    results = manager.search(
        query=args.query,
        limit=args.limit,
        quality=args.quality if args.quality != 'all' else None
    )

    # 输出结果
    if args.magnet_only:
        print(format_magnet_list(results))
    else:
        print(format_results_table(results))
        if results:
            print(f"\n💡 提示: 使用 -m 参数可仅显示磁力链接 (方便复制)")
            total = len(results)
            with_magnets = sum(1 for r in results if r['magnet'])
            print(f"📊 统计: 共找到 {total} 条结果，其中 {with_magnets} 条有磁力链接")


if __name__ == "__main__":
    main()
