# AGENTS.md — 体彩云端全域工作台 (100% 纯云端免开机架构 · Codex 专属执行规范)

## 核心铁律：只做纯云端部署，严禁配置本地常驻后台！
用户的电脑平时需要关机/断网。**绝对不要**让用户在本地挂着 `localhost` 或本地定时任务。
整套系统的实时数据抓取、双擎完场经验进化、手机锁屏弹窗推送以及前端网页托管，**100% 运行在 GitHub 免费云端（GitHub Actions 24小时云定时任务 + GitHub Pages 永久 HTTPS 手机网址 + GitHub Gist 跨设备复盘账本云同步）**。

---

## 一、当用户让你“部署到云端”时，请按以下自动化步骤执行
1. **检查 Git 与 GitHub CLI 登录态**：
   - 运行 `gh auth status`。若尚未登录，引导用户执行 `gh auth login` 完成一次浏览器授权。
2. **创建并推送到 GitHub 公开仓库（Public 仓库享受永久免费无限 Actions 额度与免费 Pages）**：
   - 在当前目录初始化 `git init -b main`，添加全部文件并提交。
   - 使用 `gh repo create sporttery-cloud-os --public --source=. --remote=origin --push`（若同名仓库已存在则直接关联并 `git push -u origin main`）。
3. **开启 Action 写权限与 GitHub Pages (`/docs` 目录)**：
   - 开启 Actions 写权限（允许云端机器人每 20 分钟自动写回最新赔率、伤病消息与经验值）：
     `gh api --method PUT repos/{owner}/{repo}/actions/permissions/workflow -f default_workflow_permissions=write`
   - 开启 GitHub Pages 指向 `main` 分支 `/docs` 目录：
     `gh api --method POST repos/{owner}/{repo}/pages -f "build_type=legacy" -f "source[branch]=main" -f "source[path]=/docs"`（若已开启则忽略 409）。
4. **配置可选手机锁屏实时推送密钥（若用户提供了频道名或 Token）**：
   - `gh secret set NTFY_TOPIC --body "<用户的ntfy频道名>"`（安卓+苹果双端免注册锁屏弹窗）
   - `gh secret set PUSHPLUS_TOKEN --body "<用户的PushPlus令牌>"`（微信直接收卡片推送）
   - `gh secret set BARK_KEY --body "<用户的iPhone Bark Key>"`（苹果锁屏响铃推送）
5. **立即触发第一次云端实时抓盘并校验**：
   - 运行 `gh workflow run cloud_24x7_autopilot.yml` 触发云端首次抓取。
   - 把生成的永久专属云端网址告诉用户：
     - 全域总工作台：`https://<用户名>.github.io/<仓库名>/`
     - 独立竞彩足球入口：`https://<用户名>.github.io/<仓库名>/football.html`
     - 独立竞彩篮球入口：`https://<用户名>.github.io/<仓库名>/basketball.html`
   - 明确告知用户：**现在可以彻底关掉本地电脑了，云端会 24 小时自动抓新消息、进化经验并往手机发推送！**

---

## 二、后续修改 UI 时的 10 大设计技能规范（严禁退化回黑底霓虹 AI 味界面）
若用户后续要求在 Codex 中继续调整 UI 或新增图表，可按需通过 `npx skills add` 安装并严格遵循 `DESIGN.md` 与以下设计准则：
- `Leonxlnx/taste-skill` & `Nutlope/hallmark`：去 AI 味，取色自真实纸张与印泥材质（暖白手账纸 `#F4F1EA`、热敏彩票白 `#FFFFFF`、朱砂红单印 `#C43227`、球场松绿 `#1B6B50`、硬木陶土橙 `#B85518`），禁用预设紫色与霓虹发光，单色线条图标。
- `jakubkrehel/skills` (`better-interface` / `better-ui`)：同心圆角层级（外框 `16px` -> 内卡 `10px` -> 控件 `7px`）、`1px` 光学细边框 + 轻柔纸面投影、等宽对齐数字 (`tabular-nums`)、320px~1440px 零溢出、完整键盘焦点环与 `prefers-reduced-motion` 支持。
- `cathrynlavery/diagram-design` & `tt-a1i/archify`：所有数据图表与业务流程图采用单文件内联 SVG、4px 网格对齐、纸张同色底板 (`#FAF8F3`)、**零阴影**出版级编辑部风格。
- `nextlevelbuilder/ui-ux-pro-max-skill` & `google-labs-code/stitch-skills`：所有视觉 Token 以根目录 `DESIGN.md` 为唯一事实源。
- **实时管道保护铁律**：修改 `docs/index.html` 界面时，严禁删除 `pullCloudAndLiveFeeds`、`runOneClickAutoFetch` 以及读取 `./daily_live_feed.json` 的实时数据接收逻辑。

---

## 三、中国体彩硬性业务红线（严禁破坏）
1. **竞彩篮球** = `客队 VS 主队`，赛果**含加时赛**，让分挂在主队；完场分差 `>=22分` 按 `0.35x` 垃圾时间降噪吸入篮球独立经验库。
2. **竞彩足球** = `主队 VS 客队`，赛果**仅算 90 分钟 + 伤停补时**（不含加时点球），吸入足球独立经验库。
3. **严禁足篮混串**：任何 `2串1` 方案必须锁定同一球种。
