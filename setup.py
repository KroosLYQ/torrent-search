from setuptools import setup, find_packages

setup(
    name="torrent-search",
    version="1.0.0",
    description="BT 资源搜索工具，支持多搜索源和画质过滤",
    author="OpenClaw Team",
    author_email="openclaw@example.com",
    url="https://github.com/YOUR_USERNAME/torrent-search",
    py_modules=["torrent_search"],
    entry_points={
        "console_scripts": [
            "torrent-search=torrent_search:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Internet :: WWW/HTTP",
    ],
    python_requires=">=3.7",
)
