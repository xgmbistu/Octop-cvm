# 01 Clarify — 原生 GET /welcome

## 框架
- Web 服务：Octop，FastAPI（Python 3.12+，uv 管理），工厂函数 `build_app(server) -> FastAPI` 位于 `src/octop/api/app.py:101`。
- 路由注册：`_RouterMount` / `_mount_routers`（`app.py:26,72,201`）统一挂载 `/api/*`；另有直接 `@app.get(...)` 装饰器路由（如 ACME challenge `app.py:137`）。
- 全局中间件：`install_jwt_auth`（`app.py:132`）、`install_setup_lockdown`、`CORSMiddleware`。
- JWT 仅守卫 `/api/*`（`api/middleware/jwt_auth.py:43`：`if not path.startswith("/api/") ... return await call_next`），setup lockdown 同样只拦 `/api/*`。因此**根路径 `/welcome` 天然免登录**，无需改鉴权白名单。
- SPA 兜底 `@app.get("/{full_path:path}")` 在 `app.py:290` 最后注册；FastAPI 按注册顺序匹配，先注册的具体 `/welcome` 会优先命中，不被兜底吞掉。

## 路由位置
- 在 `build_app` 内、`acme_http01_challenge`（`app.py:137`）之后、`_mount_routers`（`app.py:201`）之前，直接向 `app` 注册原生路由：`@app.get("/welcome", summary="Return a welcome message")`。
- 路径选根级 `/welcome`，**不要**用 `/api/welcome`（后者会触发 JWT 与 setup lockdown，违背免登录）。

## 改动范围
- 仅 `src/octop/api/app.py`：新增单个 handler，返回 `JSONResponse(content={"message": "welcome"})`。
- `JSONResponse` 已在 `app.py:13` 导入，无需新增 import。
- 契约测试文件 `tests/test_experience_welcome.py` 由平台提供/保留，本阶段不改不跑。
- 不涉及：DB/migration、config、infra、i18n、dashboard 构建产物、新增依赖、鉴权中间件。
- 分支与提交由平台收尾；本工作区为源码副本，本阶段仅写阶段文档，不改源码。

## 验收条件
- `GET /welcome` → 200，`Content-Type: application/json`，响应体精确为 `{"message":"welcome"}`。
- 不带 `Authorization` 头即可访问（路径非 `/api/`，JWT 放行）；无效/过期 token 同样放行。
- dashboard 开启/关闭两种配置下均返回 JSON，不返回 SPA 的 `index.html`。
- 契约测试 `tests/test_experience_welcome.py` 通过：`uv run pytest tests/test_experience_welcome.py -q`（本阶段不执行，留平台验收）。

## 结论
- 目标、契约、改动面与验收口径已明确，无遗留业务问题；**可进入 02 Plan**。
- 本阶段按指令不跑测试、不启动服务、不探活，不改源码。
