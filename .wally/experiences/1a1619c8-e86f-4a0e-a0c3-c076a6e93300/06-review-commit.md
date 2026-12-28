# 06 Review + Commit — 原生 GET /welcome 路由

- 阶段：06（本阶段为 Review）。任务目录 `.wally/experiences/1a1619c8-e86f-4a0e-a0c3-c076a6e93300`。
- 基线：`BASE=$(cat ../baseline-sha 2>/dev/null || cat <任务目录>/baseline-sha)` → `5c78bc27f8fbec84350d9de2d87c5b1e8d8b0256`（父级为空，取任务目录内值）。
- 当前 HEAD：`652e9cb feat: implement welcome HTTP endpoint with verified SOP`；改动已落盘并提交，本回合只读复核 + 写出审查产物，Git 提交/推送由平台收尾。

## 1. 基线对照结论（`git diff "$BASE"`）

`git diff "$BASE" --stat` → 12 files changed, 266 insertions(+)。与任务相关的生产/测试改动如下：

| 文件 | 动作 | 复核结论 |
|---|---|---|
| `src/octop/welcome.py` | 新增 | `router = APIRouter()`；`@router.get("/welcome", include_in_schema=False)` → `{"message":"welcome"}`；另提供 `create_app()` / 模块级 `app`。 |
| `src/octop/api/app.py:135-137` | 修改 | `build_app()` 内 `from octop.welcome import router as welcome_router` + `app.include_router(welcome_router)`，把 `/welcome` 注册进**现有 Web 服务**的应用工厂。 |
| `tests/test_experience_welcome.py` | 新增 | 契约测试：裸 GET 与带假 token GET，断言 200 / `application/json` / `{"message":"welcome"}`。 |
| `README.md` | 修改 | Quick Start 增「Verify the HTTP interface」段。 |
| 任务目录阶段文档 / runtime.json / test-output.txt | 新增 | SOP 产物，非运行时代码。 |

未发现对既有 `/api/*` 路由、中间件白名单、DB schema、前端、i18n、配置的改动；diff 为纯增量，范围与 01/02/03 文档一致。「原生」＝真实 FastAPI 路由经 `include_router` 挂进 `build_app()`，非代理/重写。

## 2. 「免登录」在真实 Web 服务中成立（源码复核）

- `src/octop/api/app.py:132-137`：先 `install_jwt_auth` / `install_setup_lockdown`，再挂 welcome 路由。
- `src/octop/api/middleware/jwt_auth.py:43`：`if not path.startswith("/api/") or is_jwt_exempt_request(request): return await call_next(request)`。
- `src/octop/api/middleware/setup_lockdown.py:28`：`if not path.startswith("/api/"): return await call_next(request)`。
- `/welcome` 为顶层路径、不在 `/api/` 前缀下 → 两道 HTTP 中间件均直接放行，无需 JWT / setup / DB，回归面为零。

## 3. 测试证据

- `test-output.txt`：`2 passed, 1 warning in 0.39s`（warning 为 pytest `asyncio_mode` 未知配置项，与用例无关）。
- 本回合独立复测（仅允许该契约文件，未跑全量 pytest）：`python3 -m pytest -q tests/test_experience_welcome.py` → `2 passed`；`.venv/bin/python -m pytest -q tests/test_experience_welcome.py` → `2 passed`。当前 HEAD 结果与原记录一致。
- 断言覆盖：状态码 200、`content-type` 以 `application/json` 开头、体 `{"message":"welcome"}`，且不带任何认证信息；带伪造 `Authorization` 仍 200。

## 4. HTTP 证据（`http-results.json`，已有不再重跑服务）

```json
{"url":"http://127.0.0.1:32779/welcome","status":200,
 "content_type":"application/json","body":"{\"message\":\"welcome\"}"}
```

- `04-build.md`：实际服务已启动（端口 32779），就绪探测 `/welcome` → 200。
- `05-it.md`：同上结果。与 `runtime.json` 的 `serve`（`uvicorn octop.welcome:app --host 0.0.0.0 --port {port}`）一致；`serve` 含 `{port}`、监听 `0.0.0.0`。
- 说明（非阻断）：契约测试与 HTTP 探活走的是 `welcome.py` 的轻量 `create_app()`/`app`，与 `build_app()` 共用**同一个 `router` 对象**；真实服务侧的免登录由 §2 源码复核确认。此为干净环境下规避全量 `octop run` 引导的既有设计，已在 03 文档记录，不构成缺陷。

## 5. 审查结论

- 目标四项全部满足：现有 Web 服务内新增原生 `GET /welcome`；`200` + `application/json` + `{"message":"welcome"}`；免登录；`/api/*` 行为不变。
- 强制交付物齐全：基线 diff 已执行，03/test-output/http-results 已读，`review.json` 与本文档已写。
- 无阻断问题、无回归风险、改动最小且可回滚。

**批准（approved = true，findings = []）。** Git 提交与推送由平台收尾，本回合到此停止。
