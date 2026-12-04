# 06 Review & Commit — 原生 GET /welcome

## 基线对照结论

- `BASE=$(cat ../baseline-sha || cat .../baseline-sha)` → `5c78bc27f8fbec84350d9de2d87c5b1e8d8b0256`（`../baseline-sha` 为空，回退到阶段目录文件）。
- `git diff "$BASE"` 共 11 个文件、217 行新增，无删除；按用途分两类：
  - **功能改动**：`src/octop/api/app.py`（+4）、`tests/test_experience_welcome.py`（新增，+50）、`README.md`（+1）。
  - **流程文档/契约**：阶段目录下 `00-overview.md`、`01-clarify.md`、`02-plan.md`、`03-implement.md`、`04-build.md`、`05-it.md`、`artifact-receipt.json`、`baseline-sha`、`runtime.json`、`test-output.txt`、`http-results.json`。
- 代码改动核对：
  - `src/octop/api/app.py:144` 在 ACME challenge 之后、SPA 兜底 `app.py:294` 之前注册 `@app.get("/welcome", include_in_schema=False)`，返回 `{"message": "welcome"}`，注册顺序正确，不会被 `/{full_path:path}` 吞掉。
  - `jwt_auth.py:43` 与 `setup_lockdown.py:28` 均只对 `path.startswith("/api/")` 生效；`/welcome` 不以 `/api/` 开头，天然免登录，无需改白名单。
  - 返回类型为 `dict[str, str]`，FastAPI 自动以 `application/json` 序列化，契约匹配。
  - `README.md:91` 的公开接口说明与实现一致；未触碰中间件、i18n、DB/migration/schema、前端源码与产物、`pyproject.toml`。

## 测试与 HTTP 证据

- 契约测试（仅允许 `tests/test_experience_welcome.py`）：`PATH=/workspace/.venv/bin:$PATH python -m pytest -q tests/test_experience_welcome.py`
  - 本次复核结果：`2 passed, 1 warning in 4.11s`，与 `test-output.txt`（`2 passed, 1 warning in 4.02s`）一致；唯一告警为 `asyncio_mode` 未知配置项，与同步测试无关。
  - 覆盖：200 + `application/json` + `{"message":"welcome"}` + 无鉴权头可访问。
- HTTP 探活（`http-results.json`，已存在未重跑服务）：`GET http://127.0.0.1:10025/welcome` → `status=200`、`content_type=application/json`、`body={"message":"welcome"}`。
- 测试与 HTTP 事实相互印证；未运行全量 `pytest`/`make all`（按阶段约束禁止）。

## 风险与遗留

- 无功能性缺陷。低优先级说明：`/welcome` 使用 `include_in_schema=False`，不进入 OpenAPI；契约仅要求原生 HTTP 路由与 JSON 响应，故不构成问题。
- 回滚路径清晰：删除 `app.py` 中 `/welcome` 处理函数、测试文件与 `runtime.json`，撤回 README 该行；无 DB/配置/前端残留。

## 结论

**批准（approved=true）**。diff 与文档、测试、HTTP 证据一致，满足全部验收条件（200 / application/json / {"message":"welcome"} / 免登录），可进入 Git 提交与推送（由平台收尾）。
