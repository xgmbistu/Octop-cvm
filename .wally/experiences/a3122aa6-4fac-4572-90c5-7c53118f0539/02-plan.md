# 02 Plan — 原生 GET /welcome

## 文件
- 修改：`src/octop/api/app.py` — 在 `build_app()` 内、SPA 兜底路由前注册 `@app.get("/welcome")`，返回 `{"message":"welcome"}`。
- 新增（Implement 阶段）：`tests/test_experience_welcome.py` — 契约测试，当前不存在，不得假设已有。
- 新增（Implement 阶段）：`.wally/experiences/a3122aa6-4fac-4572-90c5-7c53118f0539/runtime.json` — 平台运行契约。
- 不改动：中间件白名单、i18n、DB/migration/schema、前端源码与构建产物、`pyproject.toml`。

## 实现步骤
1. 在 `src/octop/api/app.py` 的 `build_app()` 内，注册 SPA 兜底路由之前（`app.py:285` 的 `if enable_dashboard:` 之前，紧邻 ACME challenge 路由之后）加入：
   ```python
   @app.get("/welcome", include_in_schema=False)
   async def welcome() -> dict[str, str]:
       return {"message": "welcome"}
   ```
   - `include_in_schema=False`：不进入 OpenAPI，避免触发文档元信息要求；路由本身仍是原生 FastAPI 路由。
   - 必须早于 `@app.get("/{full_path:path}")`（`app.py:290`），否则会被 SPA 兜底吞掉。
2. 不改动其他源码；无需中间件白名单、无需 i18n key、无需 DB/migration。
3. Implement 阶段新建契约测试文件 `tests/test_experience_welcome.py`（当前不存在，不得假设已有）。

## 契约测试方案
- 用 FastAPI `TestClient` 直接构建应用：`build_app(fake_server)`，用最小 stub 提供 `services.config`（关闭 dashboard 与 api_docs）即可；仅验证路由层，不启动真实服务、不连数据库。
- 断言：
  - `resp.status_code == 200`
  - `resp.headers["content-type"]` 以 `application/json` 开头
  - `resp.json() == {"message": "welcome"}`
  - 不传 `Authorization` 头同样返回 200（免登录）
- 验证命令（唯一测试范围）：`python3 -m pytest -q tests/test_experience_welcome.py`
- 禁止把 `make all` / 全量 `pytest` 写入执行计划。

## runtime.json 形状（平台契约）
路径：`.wally/experiences/a3122aa6-4fac-4572-90c5-7c53118f0539/runtime.json`
```json
{
  "test": ["python3", "-m", "pytest", "-q", "tests/test_experience_welcome.py"],
  "serve": ["octop", "run", "--host", "0.0.0.0", "--port", "{port}"]
}
```
- `test`、`serve` 均为非空命令数组；`serve` 用 `{port}` 占位符并绑定 `0.0.0.0`。
- `octop run` 的 `--host/--port` 来自 `launch.run_foreground(host, port)`；Implement 时核对 `src/octop/cli/commands/run.py` 的选项名，若不一致改用 `OCTOP_HOST=0.0.0.0 OCTOP_PORT={port}` 等价形式。
- 不得发明 `deploy` / `integration_test` 等替代字段。

## 回滚要点
- 删除 `src/octop/api/app.py` 中新增的 `/welcome` 处理函数即完全回滚。
- 同时移除 Implement 新增的 `tests/test_experience_welcome.py` 与 `runtime.json`（如由本任务创建）。
- 无数据库、schema、迁移、配置或前端产物变更，回滚无残留。
