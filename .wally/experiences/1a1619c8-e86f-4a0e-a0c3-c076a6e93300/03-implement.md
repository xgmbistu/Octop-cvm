# 03 Implement — 原生 GET /welcome 路由

- 阶段：03 Implement；分支 `feature/wally-experience-1a1619c8`；任务目录 `.wally/experiences/1a1619c8-e86f-4a0e-a0c3-c076a6e93300`。
- 约束来源：任务目录内 `01-clarify.md` / `02-plan.md`（主 SOP router 对该分支无绑定任务，按平台体验流执行）。
- 环境：`/workspace/.venv`（fastapi / httpx / uvicorn / pytest / pytest-asyncio / langchain-core），同时装入容器 `python3` 以兼容 `python3` 解析；持久沙箱 `PYTHONPATH=/workspace/src:/workspace`。

## 1. 改动文件
| 文件 | 动作 | 说明 |
|---|---|---|
| `src/octop/welcome.py` | 新增 | 唯一路由定义：`APIRouter` 上 `@router.get("/welcome", include_in_schema=False)` → `{"message":"welcome"}`；另提供 `create_app()` 与模块级 `app`。 |
| `src/octop/api/app.py` | 修改 | `build_app()` 内 `install_*` 之后 `app.include_router(welcome_router)`，把 `/welcome` 注册进现有 Web 服务（顶层路径）。 |
| `tests/test_experience_welcome.py` | 新增 | 契约测试：`TestClient` 裸 GET 与带假 token GET，断言 200 + `application/json` + `{"message":"welcome"}`；自带 src 路径修正，不依赖 PYTHONPATH。 |
| `README.md` | 修改 | Quick Start 新增「4. Verify the HTTP interface」记录 `GET /welcome` 免登录接口。 |
| `runtime.json`（任务目录） | 新增 | `test` / `serve` 命令数组，`serve` 含 `{port}`、监听 `0.0.0.0`。 |
| `03-implement.md`（本文件） | 新增 | 阶段记录。 |

## 2. 设计要点
- 「原生 + 免登录」：`/welcome` 为顶层路径；`jwt_auth.py:43` 与 `setup_lockdown.py:28` 均对 `not path.startswith("/api/")` 直接放行，无需改中间件白名单、无需 DB/setup。
- 单一路由来源：`welcome.py` 的 `router` 同时被 `build_app()`（完整服务）与模块级 `app`（轻量 serve 入口）复用，避免重复定义。
- serve 入口仅依赖 fastapi/uvicorn，不做全量 `octop run` 引导（规避干净环境全量引导失败）；`--app-dir /workspace/src` 显式加入模块搜索路径，不依赖 PYTHONPATH。
- 契约测试用 `create_app()`（与 serve 同源 `router`），不启动子进程、不碰 DB/网络。

## 3. runtime.json
```json
{"test": ["python3", "-m", "pytest", "-q", "tests/test_experience_welcome.py"],
 "serve": ["python3", "-m", "uvicorn", "octop.welcome:app", "--host", "0.0.0.0", "--port", "{port}", "--app-dir", "/workspace/src"]}
```

## 4. 验证命令与结果
- 契约测试（实际执行）：`python -m pytest -q tests/test_experience_welcome.py`
  结果：`2 passed, 1 warning in 0.40s`（warning 为项目 `asyncio_mode` 未知配置项提示，与用例无关）。
- runtime.json test 复核：`python3 -m pytest -q tests/test_experience_welcome.py` → `2 passed`。
- 无 PYTHONPATH 复核：`env -u PYTHONPATH python3 -m pytest -q tests/test_experience_welcome.py` → `2 passed`。
- serve 探活（实际启动临时服务，`{port}=18099`）：
  `python3 -m uvicorn octop.welcome:app --host 0.0.0.0 --port 18099 --app-dir /workspace/src`
  裸 `GET /welcome`（未带任何认证）结果：
  ```
  HTTP/1.1 200 OK
  content-type: application/json
  {"message":"welcome"}
  ```
  uvicorn 日志：`"GET /welcome HTTP/1.1" 200 OK`。

## 5. 范围与回滚
- 仅改 1 个生产文件 + 1 个共享模块 + 1 个测试 + README + 阶段文档；未跑全量 pytest / 全量门禁，未动前端、i18n、DB、配置、中间件白名单。
- 回滚：删除 `welcome.py` / 测试文件，撤销 `app.py` 的 include 与 README 段，删除 runtime.json / 03 文档。

## 6. 结论
5 项强制交付物齐全，契约测试与临时服务探活均通过 → 03 Implement 完成。
