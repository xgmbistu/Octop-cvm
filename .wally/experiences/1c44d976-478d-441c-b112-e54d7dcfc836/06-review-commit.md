# 06 Review + Commit — 原生 GET /welcome

## 对照基线
- BASE：`5c78bc27f8fbec84350d9de2d87c5b1e8d8b0256`（取自 `../baseline-sha`，与阶段目录内一致）。
- `git diff "$BASE"` 共 11 文件、232 行新增，无删除。按性质分两类：

**源码与契约（本次审查重点）**
| 文件 | 改动 |
|------|------|
| `src/octop/api/app.py` | 在 `build_app` 内 ACME challenge（137 行）之后注册 `@app.get("/welcome", summary=...)`，返回 `JSONResponse(content={"message": "welcome"})`。共 4 行，`JSONResponse` 原已导入。 |
| `tests/test_experience_welcome.py` | 新增契约测试，4 个用例：无鉴权精确 JSON、dashboard 开启仍返回 JSON、无效 token 放行、`POST` → 405。 |
| `README.md` | 新增 “Public endpoints” 小节与 curl 示例。 |

**阶段文档与平台产物**：`00-overview.md`、`01-clarify.md`、`02-plan.md`、`03-implement.md`、`artifact-receipt.json`、`baseline-sha`、`runtime.json`、`test-output.txt`。其中 `00-overview.md` 的 06 项仍为 `[ ]`，收尾文档由本阶段补齐。

## Diff 结论
- 改动面最小且目标对齐：唯一运行时代码是一个根级原生路由，未触碰 DB/migration、config、infra、i18n、dashboard、鉴权中间件与依赖声明，回滚即删除 4 行。
- 路由契约正确：`JSONResponse` 保证 `Content-Type: application/json`；`{"message":"welcome"}` 精确无多余字段。
- 免登录成立：`GET /welcome` 非 `/api/*`，`jwt_auth.py:43` 与 `setup_lockdown.py:28` 均直接 `call_next`，无效 token 不影响结果（已由测试覆盖）。
- 注册顺序正确：`/welcome` 在 `app.py:144`，SPA 兜底 `/{full_path:path}` 在 `app.py:294`，FastAPI 先注册者优先，JSON 不被 `index.html` 吞掉（dashboard 开/关双配置均已测试）。
- `POST /welcome` → 405，仅 GET 语义，符合预期。
- 无安全、并发、资源泄露或跨模块副作用问题；无硬编码密钥或敏感信息。

## 测试证据
- `test-output.txt`：`4 passed, 1 warning in 4.87s`。warning 为 pytest `asyncio_mode` 未知配置提示，与用例无关。
- 仅运行指定契约测试 `tests/test_experience_welcome.py`，未执行全量门禁；改动范围小且无前端/DB 变更，审查认可该取证方式。
- `03-implement.md` 记录的实启验证（`--host 127.0.0.1 --port 18088`）同样是 200 + JSON。

## HTTP 证据
- `http-results.json`：`GET http://127.0.0.1:10019/welcome` → `status=200`，`content_type=application/json`，`body={"message":"welcome"}`。
- 与契约测试结论一致， live 行为满足验收条件；已有结果有效，本阶段未重复启动服务。

## 结论
- **批准（approved=true）**，findings 为空。交付物齐全，可进入平台 Git 提交与推送收尾。
- 说明：`00-overview.md` 进度项未勾选、runtime.json 中 `serve` 绑定 `0.0.0.0` 均由平台收尾处理，不作为阻断项。
