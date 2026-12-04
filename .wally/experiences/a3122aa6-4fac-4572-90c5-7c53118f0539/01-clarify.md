# 01 Clarify — 原生 GET /welcome

## 框架与启动链路
- Web 框架：FastAPI（Python 3.12+），应用工厂 `build_app(server)` 位于 `src/octop/api/app.py:101`。
- 服务启动：`octop run` → `launch.run_foreground()` → uvicorn（见 `src/octop/launch.py:56`）。
- 入口脚本：`octop = "octop.cli.main:cli"`（`pyproject.toml:96`）。

## 路由注册位置
- 所有 API 通过 `_mount_routers()` 挂载，前缀均为 `/api`（`src/octop/api/app.py:201`）。
- 裸路径（非 `/api`）路由采用 `@app.get(...)` 直接注册，如 ACME challenge（`app.py:137`）。
- 末尾存在 SPA 兜底路由 `@app.get("/{full_path:path}")`（`app.py:290`），FastAPI 按注册顺序匹配，**新增的 `/welcome` 必须注册在兜底路由之前**才能命中。

## 免登录分析（关键）
- `jwt_auth` 中间件仅对 `path.startswith("/api/")` 强制鉴权（`api/middleware/jwt_auth.py`）。
- `setup_lockdown` 中间件同样仅拦截 `/api/*`（`api/middleware/setup_lockdown.py`）。
- 结论：`/welcome` 不以 `/api/` 开头，天然绕过两道中间件，**无需改白名单、无需 `Depends(current_user)`**。

## 改动范围
- 仅修改 `src/octop/api/app.py`：在 `build_app()` 内、SPA 兜底路由之前新增一个 `@app.get("/welcome")` 处理函数，返回 `{"message": "welcome"}`。
- FastAPI 自动将 `dict` 序列化为 `application/json`，无需手工构造 JSONResponse。
- 不涉及 i18n、DB、migration、schema、domain 逻辑；不改前端、不改构建产物。

## 验收条件
1. `GET /welcome` 返回 HTTP 200。
2. `Content-Type` 为 `application/json`。
3. 响应体精确为 `{"message":"welcome"}`。
4. 不携带任何鉴权头即可访问（免登录）。
5. 契约测试 `tests/test_experience_welcome.py` 通过；本阶段不运行测试、不探活。

## 结论
需求边界清晰、改动单点、风险低，**可进入 02 Plan**。
