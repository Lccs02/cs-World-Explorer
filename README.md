# cs-World-Explorer

**World Explorer · 世界探索馆**

一座个人数字探索馆。首页提供交互地图、国家对比、每日探索和本地手记。四个专题分别讨论集装箱、集成电路、灌溉治理与城市街区。

## 本地运行

使用 Node.js 24、npm 与 Python 3.10+。项目已包含数据和图片，日常运行无需 API 密钥。

```sh
npm ci
npm run dev
```

打开终端输出的本地地址。构建生产版和检查复现结果：

```sh
npm test
python3 scripts/verify_atlas.py
npm run build
python3 -m http.server 8080 --directory dist
```

生产版可在 localhost 或 HTTPS 上缓存站点资源，首次联网打开且缓存完成后可离线回看。手记保存在当前域名、当前浏览器的 localStorage 中；清理站点存储会移除手记。手记页支持 JSON 导出。

## 使用

- 地图可选年份、指标、国家或地区，支持缩放和平移。搜索支持中英文国家名和 ISO 代码。
- 国家对比支持 2–3 个经济体，使用相同年份、单位和原始观测。地图传入的国家、年份和指标会带入对比页。
- 展览按事实、理论与策展观点组织，包含历史时间轴、原始出处与可线下完成的观察任务。
- 查看页脚「数据与出处」了解统计范围，或下载带测试和数据的源码包。

## 数据与架构

React、TypeScript、Vite 与 Tailwind CSS 构成静态前端。客户端以哈希路径导航，资源使用相对路径，支持仓库子路径部署。所有统计计算读取同一套年度快照。详情见 [DATA_SOURCES.md](DATA_SOURCES.md)。封面信息见 [CREDITS.txt](public/art/CREDITS.txt)，地球图生成方式见 [build-globe.py](scripts/build-globe.py)。验收范围见 [TEST_REPORT.md](TEST_REPORT.md)。

## GitHub Pages

网站地址为 <https://lccs02.github.io/cs-World-Explorer/>。仓库从 `gh-pages` 分支的根目录发布。推送到 `main` 时，GitHub Actions 会运行测试、核验数据并构建网站，再将构建产物同步到 `gh-pages` 并请求发布。也可以在 Actions 中从 `main` 手动运行 **Publish World Explorer to Pages**。
