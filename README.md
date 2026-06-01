# 贝壳网（福州）爬虫 - 示例工程

说明：该工程使用 Python，支持使用本地 `cloakbrowser` 可执行文件抓取页面（优先）。

快速开始：

1. 创建虚拟环境并安装依赖：

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. 如果需要复用登录状态，请把已导出的 cookies 写入 `cookies.json`（JSON 对象，键值对形式）。

3. 运行示例：

```bash
python run_example.py
```

说明：示例使用的 `cloakbrowser` 路径为 `C:\Users\10341\workspace\cloakbrowser-binary`，如有不同请在 `run_example.py` 中修改或使用环境变量覆盖。

合规提示：仅作学术研究使用。请遵守贝壳网服务条款、robots.txt，并限制抓取频率以降低对方服务器负载。
