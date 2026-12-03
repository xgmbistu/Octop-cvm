# 01 Clarify — 原生 GET /welcome 路由

- 阶段：01 Clarify（本回合与 02 Plan 合并产出）
- 模式：repository；任务目录：`.wally/experiences/1a1619c8-e86f-4a0e-a0c3-c076a6e93300`
- 平台已采集事实直接采用，未做全仓探查；本阶段不改源码、不跑测试/服务/HTTP。

## 1. 目标（可度量）
在现有 Web 服务中新增**原生** `GET /welcome`：
- 状态码 `200`
- 响应头 `Content-Type: application/json`
- 响应体严格为 `{"message":"welcome"}`
- **免登录**（无需 JWT、无需完成 setup）

## 2. 框架与路由位置
- 框架：FastAPI（`fastapi>=0.110`）+ uvicorn（`uvicorn[standard]>=0.27`），`pyproject.toml:14-29`。
- 应用工厂：`src/octop/api/app.py` 的 `build_app(server: OctopServer) -> FastAPI`；
  `app = FastAPI(...)` 之后即路由注册处。
- 已有先例：`build_app()` 内内联 `@app.get("/.well-known/acme-challenge/{token}", include_in_schema=False)`，
  另有 `_mount_routers()` 以 `app.include_router(...)` 挂载 `/api/*` 路由。
  「原生」= 直接在工厂内联注册，不新建 router 文件、不引入依赖。
- 启动入口：`octop run` → `src/octop/cli/commands/run.py:133`，转
  `src/octop/launch.py:56` 的 `run_foreground()` → `uvicorn.Config/uvicorn.Server`；
  `--host` / `--port` 选项见 `run.py:134-135`，默认 `127.0.0.1:8088`（`config.py:126-127`）。

## 3. 免登录可行性（关键约束）
- `api/middleware/jwt_auth.py:43`：`if not path.startswith("/api/") or is_jwt_exempt_request(request): return await call_next(request)`
- `api/middleware/setup_lockdown.py` 的 `_lockdown` 同样对 `not path.startswith("/api/")` 直接放行。
- 结论：把路由挂在**顶层** `/welcome`（不在 `/api/` 前缀下）即可天然绕过两道中间件，
  无需改中间件白名单、无需用户/DB 初始化。这是「原生 + 免登录」的最小实现。

## 4. 改动范围（最小）
- 生产代码：`src/octop/api/app.py` 的 `build_app()` 内新增一个 `@app.get("/welcome")` 处理函数，
  返回 `{"message": "welcome"}`（FastAPI 自动 JSON 化 / `JSONResponse`）。
  不新增 router 文件、不动 DI/DB/配置、不改其他路由。
- 契约测试：`tests/test_experience_welcome.py`（**Implement 阶段创建**，平台当前无此文件）。
- 文档/配置：`runtime.json`（形状见 02-plan）由后续阶段按平台契约落盘。
- 明确不做：前端、i18n、OpenAPI tag 扩展、全量测试、部署脚本改造。

## 5. 验收条件
- `python3 -m pytest -q tests/test_experience_welcome.py` 通过；断言裸 `GET /welcome` → 200、
  `application/json`、体 `{"message":"welcome"}`，且不带任何认证信息。
- 通过 `runtime.json` 的 `serve` 以 `0.0.0.0:{port}` 启动后，裸 HTTP GET `/welcome` 结果同上。
- 回归：现有 `/api/*` 路由与中间件行为不变（未改动 `/api/` 前缀链路）。

## 6. 未决问题
无。平台已定契约（含 runtime.json 形状、契约测试路径），输入充分。

## 7. 结论
需求、范围、入口、免登录路径均已明确，验收可度量 → **可进入 02 Plan**。
