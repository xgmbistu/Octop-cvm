# 03 Implement + UT + Docs — 原生 GET /welcome

## 基本信息
- 分支：`feature/wally-experience-1c44d976`
- 目标：原生 `GET /welcome` → `200` + `application/json` + `{"message":"welcome"}`，免登录。
- 阶段结论：**已完成**。源码、契约测试、README、runtime.json 四项交付物齐全；未提交/推送，由平台收尾。

## 改动文件
| 文件 | 改动 |
|------|------|
| `src/octop/api/app.py` | 在 `build_app` 内 ACME challenge 之后、`_mount_routers` 之前注册 `@app.get("/welcome", summary="Return a welcome message")`，返回 `JSONResponse(content={"message": "welcome"})`。`JSONResponse` 原已导入，无新增依赖。注册顺序早于 SPA 兜底 `/{full_path:path}`，不会被 index.html 吞掉。 |
| `tests/test_experience_welcome.py` | 新增契约测试，4 个用例：无鉴权返回精确 JSON、dashboard 开启时仍返回 JSON、无效 token 仍放行、`POST /welcome` 返回 405。使用 `TestClient(build_app(stub_server))`，stub 仅提供 config；JWT/setup 中间件只拦截 `/api/*`，不触碰根路径。 |
| `README.md` | 在 “### 3. Run” 后新增 “### Public endpoints” 小节，列明 `GET /welcome` 的鉴权与响应，并给出 curl 示例。 |
| `.wally/experiences/1c44d976-478d-441c-b112-e54d7dcfc836/runtime.json` | 新增平台约定的 `test` / `serve` 命令数组；`serve` 用真实 CLI `python3 -m octop.cli.main run --host 0.0.0.0 --port {port}`。 |

未改：DB/migration、config、infra、i18n、dashboard、鉴权中间件、依赖声明。

## 环境准备
- 按项目配置在 `/workspace` 创建 `.venv`：`uv sync --frozen`。
- 首次 `uv sync` 因 `evdev`（`pynput` 的可选依赖）缺少内核头文件编译失败；改用
  `uv sync --frozen --no-install-package evdev` 成功。该包与 Web 路由无关。
- 验证容器内解释器可用：`/workspace/.venv/bin/python3` 可导入 `fastapi`、`httpx`、`octop`。

## 测试命令与结果
```
cd /workspace && PATH=/workspace/.venv/bin:$PATH python -m pytest -q tests/test_experience_welcome.py
```
结果：`4 passed, 1 warning in 5.29s`（warning 为 pytest 配置 `asyncio_mode` 的未知选项提示，与本用例无关）。
只运行指定契约测试文件，未执行全量 `pytest` / `pytest tests`。

## serve 验证（runtime.json 命令）
以 `--host 127.0.0.1 --port 18088` 实启临时服务并探测：
```
HTTP 200 application/json {"message":"welcome"}
```
Uvicorn 正常启动/关闭；`GET /welcome` 命中原生路由，未走 SPA 兜底。

## 验证要点回顾
- `GET /welcome` 无 `Authorization` 头 → `200`，精确 `{"message":"welcome"}`。
- 根路径非 `/api/`，JWT 与 setup lockdown 中间件均直接 `call_next`，天然免登录。
- dashboard 开启（带 catch-all）时仍返回 JSON，证明注册顺序正确。
- `POST /welcome` → `405`，确认仅 GET 语义。

## 回滚
删除 `src/octop/api/app.py` 中 `/welcome` 路由块即可完全回滚；无 DB/配置/持久化状态变更。
