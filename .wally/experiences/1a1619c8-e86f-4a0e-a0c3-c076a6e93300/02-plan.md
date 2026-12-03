# 02 Plan — 原生 GET /welcome 路由

- 关联 01-clarify.md（本回合合并产出）；后续 03 Implement / 05 IT 按此执行。
- 验证范围仅契约测试 `tests/test_experience_welcome.py`；不纳入项目全量门禁或全量测试套件。

## 1. 实现步骤（Red → Green → Refactor）
1. Red：Implement 新建 `tests/test_experience_welcome.py`，先写失败断言。
2. Green：在 `src/octop/api/app.py::build_app()` 的 `app = FastAPI(...)` 之后新增内联路由
   （仿现有 `acme_http01_challenge`）：
   `@app.get("/welcome", include_in_schema=False)` → `async def welcome(): return {"message": "welcome"}`
   保持顶层路径（非 `/api/` 前缀）→ 天然免登录（`jwt_auth.py:43`、`setup_lockdown.py`
   均对 `not path.startswith("/api/")` 直接放行）。
3. Refactor：确认无新增 import、无孤儿符号；不改其他代码。
4. Docs：无需新增 i18n / OpenAPI tag（路由 `include_in_schema=False`）。

## 2. 具体文件与命令
| 动作 | 文件 | 说明 |
|---|---|---|
| 改 1 处 | `src/octop/api/app.py` | `build_app()` 内新增 `@app.get("/welcome")` |
| 新增 | `tests/test_experience_welcome.py` | 契约测试（Implement 创建） |
| 按契约落盘 | `runtime.json`（任务目录） | 形状见 §4 |

只读定位（供 Implement 复核，不改动）：`src/octop/cli/commands/run.py:133`
（`octop run`，`:134-135` 为 `--host/--port`）、`src/octop/launch.py:56`
（`run_foreground()` → `uvicorn.Config`）、`src/octop/config.py:126-127`
（默认 `127.0.0.1:8088`）、`src/octop/api/middleware/jwt_auth.py:43` 与
`setup_lockdown.py`（顶层路径放行）。

执行/验证命令（仅契约范围）：
- `python3 -m pytest -q tests/test_experience_welcome.py`
- 服务启动：`octop run --host 0.0.0.0 --port {port}`；Implement 需实测该全量引导
  在目标环境可用，否则改由等价最小 uvicorn 入口暴露同一 `build_app` 应用，端口仍取 `{port}`。

## 3. 契约测试方案（`tests/test_experience_welcome.py`）
- 用 `fastapi.testclient.TestClient` 对 `build_app()` 产出的应用发 `client.get("/welcome")`，
  **不携带** Authorization / Cookie / access_token。
- 断言：`status_code == 200`；`content-type` 以 `application/json` 开头；
  `resp.json() == {"message": "welcome"}`。
- 可选补一条：带无效 token 仍 200（验证不在 `/api/` 拦截链上）。
- 测试自洽：不启动子进程、不依赖外部服务、不碰 DB/网络。

## 4. runtime.json 形状（平台契约，原样采用）
```json
{"test": ["python3", "-m", "pytest", "-q", "tests/test_experience_welcome.py"],
 "serve": ["octop", "run", "--host", "0.0.0.0", "--port", "{port}"]}
```
- `test` / `serve` 均为非空命令数组；`serve` 含 `{port}` 占位符并监听 `0.0.0.0`。
- 不新增 `deploy` / `integration_test` 等替代字段；验证范围仅上述契约测试。

## 5. 回滚要点
- 改动仅 1 个生产文件 + 1 个测试文件：删除该路由函数与测试文件即可
  （`git checkout -- src/octop/api/app.py` + 删除 `tests/test_experience_welcome.py`）。
- 无 schema 迁移 / 配置写入 / 依赖变更 / 中间件白名单改动 → 无数据或状态回滚成本。
- 若 `runtime.json` 已落盘，回滚时一并还原。
- 风险：`octop run` 全量引导在干净环境可能失败；Implement 须以 `0.0.0.0:{port}` 实测
  `/welcome` 探活，失败则换等价最小入口，但不改验收契约。
