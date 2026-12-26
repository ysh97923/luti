# Weixue Editor Server

编辑器辅助服务，默认端口 `7003`。提供纯文本/富文本转换、飞书文档导入和 LaTeX 公式 SVG 接口。

## 环境版本

| 环境 | 版本 |
| --- | --- |
| Server | `1.0.0` |
| Node.js | `24.18.0` LTS |
| pnpm | `10.34.0` |
| TypeScript | `5.9.3` |
| Docker 基础镜像 | `node:24-bookworm-slim` |
| Docker Engine | `24.0+` |
| Docker Compose | `2.20+` |
| 推荐系统 | Ubuntu `22.04/24.04` LTS 或其他现代 Linux |

普通部署使用以上 Node/pnpm 版本；Docker 使用 Node 24 的 Debian Bookworm slim 镜像，随镜像标签更新补丁版本。Node 20 已不再作为生产运行版本。

## 配置方式

默认配置在 `src/config/base-config.ts`，并已完整同步到以下带注释的环境文件：

- `.env.development` / `.env.development.example`：本地开发配置。
- `.env.production` / `.env.production.example`：生产部署配置。
- OSS 默认配置和 AccessKey 按项目要求保留，并在上述环境文件中同步。
- 环境变量优先于 `base-config.ts` 的默认值。
- `pnpm run dev` 自动读取 `.env.development`；`pnpm start` 自动读取存在的 `.env.production`；Docker Compose 通过 `env_file` 读取 `.env.production`。

从模板初始化生产配置时执行：

```bash
cd server
cp .env.production.example .env.production
openssl rand -base64 48
```

编辑 `.env.production`，至少填写：

```dotenv
NODE_ENV=production
API_AUTH_TOKEN=上一步生成的随机字符串
```

常用配置：

- `PORT=7003`：服务端口。
- `TRUST_PROXY=true`：前面有可信 Nginx 时使用；直接运行时设为 `false`。
- `REQUIRE_API_AUTH=true`：生产接口开启 Bearer Token 鉴权。
- `FEISHU_APP_ID`、`FEISHU_APP_SECRET`：使用飞书导入时填写。
- `OSS_ACCESS_KEY_ID`、`OSS_ACCESS_KEY_SECRET`、`OSS_BUCKET`：默认值已同步，可按部署环境覆盖。

应用代码不处理跨域，也不会输出 `Access-Control-Allow-*` 响应头。需要浏览器跨域访问时，统一在 Nginx/API 网关配置来源白名单和预检请求。

调用生产接口时携带：

```http
Authorization: Bearer <API_AUTH_TOKEN>
```

`API_AUTH_TOKEN` 不要放进公开的 Vue、H5 或小程序构建产物，应由业务后端调用本服务。

## Docker 部署

确保已经安装 Docker Engine 和 Docker Compose v2，然后在 `server/` 目录执行：

```bash
docker build --pull \
  --build-arg APP_VERSION=1.0.0 \
  -t weixue-editor-server:1.0.0 .

WEIXUE_EDITOR_SERVER_IMAGE=weixue-editor-server:1.0.0 \
docker compose -f compose.production.yml up -d
```

查看状态和日志：

```bash
docker compose -f compose.production.yml ps
docker compose -f compose.production.yml logs -f editor-server
```

健康检查：

```bash
curl http://127.0.0.1:7003/api/editor/health
```

停止服务：

```bash
docker compose -f compose.production.yml down
```

Compose 默认只把端口绑定到宿主机 `127.0.0.1:7003`，推荐再通过 Nginx 提供 HTTPS。Nginx 示例在 `deploy/nginx.conf`。

公式 SVG 缓存保存在命名卷 `formula-svg-cache`，挂载到 `/app/.cache/formula-svg`；其余容器文件系统仍为只读。重建、重启容器及普通 `docker compose down` 会保留缓存，`down -v` 会删除缓存卷。镜像预先给缓存目录设置了 `node` 用户写权限。

## 多公式题目的缓存与限流

`GET /formulaToSvg?formula=...` 的请求方式与 SVG 返回格式保持不变，无需 CDN、OSS 或 Redis。

- 首次生成后写入内存和本机磁盘；相同公式的并发请求共用一次生成任务。
- 缓存键包含公式及渲染版本。修改 MathJax 版本、字体或渲染配置时，需要同步更新 `formulaToSvgService.ts` 的 `CACHE_VERSION`。
- 内存按最近使用顺序淘汰，默认最多 64 MiB / 5000 条；磁盘默认约 256 MiB / 5000 条，7 天过期，写入时定期清理。清理间隔内磁盘占用可能暂时超过目标。单条超过 1 MiB 的结果正常返回但不缓存。
- 磁盘读写失败时记录 `formula_cache_io_error`，仍使用内存缓存和实时生成，避免因目录权限导致公式无法显示。
- `X-Formula-Cache` 响应头为 `MISS`（新生成）、`MEMORY`、`DISK` 或 `COALESCED`（共享正在处理的请求）。浏览器成功响应仍缓存 24 小时。

默认配置按一套 90 道题、每题约 10 个公式，并允许快速切题设置：

| 配置 | 默认值 | 含义 |
| --- | --- | --- |
| `RATE_LIMIT_WINDOW_MS` | `60000` | 应用层计数窗口 |
| `FORMULA_RATE_LIMIT_MAX_REQUESTS` | `6000` | 每 IP、每进程、每窗口公式总请求数，包含缓存命中 |
| `FORMULA_RENDER_RATE_LIMIT_MAX_REQUESTS` | `1200` | 每 IP、每进程、每窗口实际提交生成的新公式数；缓存命中和合并请求不重复计数 |
| `FORMULA_MAX_PENDING_RENDERS` | `1000` | 每进程正在生成及等待生成的不同公式数量上限 |
| Nginx `editor_formula` | `100r/s`、`burst=1000 nodelay` | 每 IP 请求速率与突发额度 |
| Nginx 公式连接限制 | `256` | 同 IP 活跃连接限制（HTTP/2 按并发请求计数） |

公式仍串行生成以保护共享的 MathJax 实例；900 个首次出现的公式有生成额度，但耗时取决于公式复杂度和机器性能，不建议一次并发加载全部 900 个公式。排队已满返回 `503`，额度耗尽返回 `429`，均携带 `Retry-After`。普通 API 保持原有 120 次/分钟限制。

总请求额度通过 `RateLimit-*` 响应头查看，新生成请求还会带 `Formula-RenderLimit-*`。Nginx 拒绝的请求没有应用层响应头，需结合 Nginx 日志判断。

缓存配置见 `.env.development` / `.env.production` 中的 `FORMULA_CACHE_*`。普通部署默认目录为工作目录下的 `.cache/formula-svg`，运行用户需要写权限；Docker Compose 固定使用卷挂载目录。多进程可以共享磁盘目录，内存缓存、并发合并与生成额度仍按进程独立维护。

已有部署升级时，需要更新实际使用的环境文件、重建并重启服务，同时同步 `deploy/nginx.conf` 中的公式配置并执行 `nginx -t` 后重载；只更新其中一层仍会受到旧限流限制。

回归验证：

```bash
pnpm run typecheck
pnpm run build
pnpm run test:formula
pnpm run verify:production
```

## 普通部署

下面以 Ubuntu 和部署目录 `/opt/weixue-editor-server` 为例。安装并切换到指定版本：

```bash
nvm install 24.18.0
nvm use 24.18.0
corepack enable
corepack prepare pnpm@10.34.0 --activate
```

systemd 不会读取交互式终端中的 NVM 配置。把当前选中的 Node `24.18.0` 安装为本服务专用的固定运行文件：

```bash
node --version
# 必须输出 v24.18.0
sudo install -o root -g root -m 755 "$(command -v node)" /usr/local/bin/weixue-editor-node
/usr/local/bin/weixue-editor-node --version
```

安装、检查并构建：

```bash
cd /opt/weixue-editor-server
pnpm install --frozen-lockfile
pnpm run typecheck
pnpm run build
pnpm run verify:production
```

准备文件权限并安装仓库提供的 systemd 服务：

```bash
sudo chown -R "$USER":www-data /opt/weixue-editor-server
sudo chmod 750 /opt/weixue-editor-server
sudo chmod 640 /opt/weixue-editor-server/.env.production
sudo install -d -o www-data -g www-data -m 750 /opt/weixue-editor-server/.cache/formula-svg

sudo cp deploy/weixue-editor-server.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now weixue-editor-server
```

该服务直接运行构建后的 `dist/index.js`，从 `.env.production` 读取环境变量，并提供开机启动、异常退出自动重启、资源限制和 SIGTERM 优雅停机，不需要安装 PM2。

### 多实例 systemd 部署

需要利用多个 CPU 核心时，可以使用 `deploy/weixue-editor-server@.service` 同时运行多个独立进程。不要同时启用上面的单实例 `weixue-editor-server.service`。

安装模板并为两个实例准备端口覆盖文件：

```bash
sudo systemctl disable --now weixue-editor-server 2>/dev/null || true
sudo install -d -o root -g www-data -m 750 /etc/weixue-editor-server
sudo cp deploy/weixue-editor-server@.service /etc/systemd/system/
sudoedit /etc/weixue-editor-server/7003.env
sudoedit /etc/weixue-editor-server/7004.env
```

`/etc/weixue-editor-server/7003.env`：

```dotenv
PORT=7003
```

`/etc/weixue-editor-server/7004.env`：

```dotenv
PORT=7004
```

启动并设置两个实例开机自启：

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now weixue-editor-server@7003 weixue-editor-server@7004
sudo systemctl status weixue-editor-server@7003 weixue-editor-server@7004 --no-pager
```

多实例时，将 Nginx 配置中的 upstream 调整为：

```nginx
upstream weixue_editor_server {
    least_conn;
    server 127.0.0.1:7003 max_fails=3 fail_timeout=30s;
    server 127.0.0.1:7004 max_fails=3 fail_timeout=30s;
    keepalive 32;
}
```

修改后执行 `sudo nginx -t && sudo systemctl reload nginx`。每个实例默认最多使用 1 个 CPU 和 1 GiB 内存；增加实例前应确认服务器资源。应用层限流是每个进程独立计数，多实例部署必须保留 Nginx 的统一限流。

查看运行状态和实时日志：

```bash
sudo systemctl status weixue-editor-server --no-pager
sudo journalctl -u weixue-editor-server -f
curl http://127.0.0.1:7003/api/editor/health
```

多实例日志和健康检查：

```bash
sudo journalctl -u weixue-editor-server@7003 -u weixue-editor-server@7004 -f
curl http://127.0.0.1:7003/api/editor/health
curl http://127.0.0.1:7004/api/editor/health
```

后续更新代码时重新安装、检查、构建，然后重启服务：

```bash
cd /opt/weixue-editor-server
pnpm install --frozen-lockfile
pnpm run typecheck
pnpm run build
pnpm run verify:production
sudo systemctl restart weixue-editor-server
sudo systemctl status weixue-editor-server --no-pager
```

多实例更新时使用：

```bash
sudo systemctl restart weixue-editor-server@7003 weixue-editor-server@7004
sudo systemctl status weixue-editor-server@7003 weixue-editor-server@7004 --no-pager
```

停止或取消开机启动：

```bash
sudo systemctl stop weixue-editor-server
sudo systemctl disable weixue-editor-server
```

多实例停止和取消开机启动：

```bash
sudo systemctl disable --now weixue-editor-server@7003 weixue-editor-server@7004
```

如果实际部署目录不是 `/opt/weixue-editor-server`，需要同步修改 service 文件中的 `WorkingDirectory`、`EnvironmentFile`、`ExecStartPre` 和 `ExecStart`。升级 Node 版本后，应重新执行 `install` 命令更新 `/usr/local/bin/weixue-editor-node`。Nginx 仍然反向代理到 `127.0.0.1:7003`。

## 本地开发

```bash
pnpm install
pnpm run dev
```

`pnpm run dev` 自动读取 `.env.development`；需要新增或调整配置时，修改该文件并重启服务。

- 服务地址：`http://localhost:7003`
- 健康检查：`http://localhost:7003/api/editor/health`
- 开发接口文档：`http://localhost:7003/doc/`

Swagger/Knife4j 只在 `pnpm run dev` 的开发入口启用，生产构建和生产镜像中不包含。
