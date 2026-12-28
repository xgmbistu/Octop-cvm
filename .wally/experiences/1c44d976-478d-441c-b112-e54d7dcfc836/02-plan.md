# 02 Plan — 原生 GET /welcome

## 实现步骤
1. 编辑 `src/octop/api/app.py`，在 `build_app` 内 `acme_http01_challenge`（~137 行）之后、`_mount_routers`（~201 行）之前插入：
   ```python
   @app.get("/welcome", summary="Return a welcome message")
   async def welcome() -> JSONResponse:
       return JSONResponse(content={"message": "welcome"})
   ```
   `JSONResponse` 已在 `app.py:13` 导入，无需新增 import；`summary` 保证 OpenAPI 可读。必须用 `JSONResponse`（或返回 `dict`）确保 `Content-Type: application/json`，不可用 `PlainTextResponse`。
2. 不新建 router、不改 `install_jwt_auth`（JWT 仅校验 `/api/*`，根路径天然公开）、不改 config/i18n/DB/dashboard。
3. 不提交源码；Git 提交与推送由平台收尾。

## 具体文件与命令
- 唯一源码改动：`src/octop/api/app.py`。
- 契约测试：`tests/test_experience_welcome.py`（沿用 `tests/support/app.py` 的 app fixture 思路，TestClient 构造 `build_app`）。
- 验证命令（后续阶段执行，本阶段不跑）：
  - `uv run pytest tests/test_experience_welcome.py -q`
- 无需：`cd dashboard && npx tsc --noEmit`、`make build-frontend`（无前端改动）。

## 契约测试方案
- 用 `fastapi.testclient.TestClient` 包裹 `build_app(server)`；用测试 support 构造最小 server，分别关闭/开启 dashboard 以覆盖 SPA 兜底。
- 用例：
  1. `GET /welcome` 无请求头 → 200；`content-type` 以 `application/json` 开头；`resp.json() == {"message":"welcome"}`（精确，无多余字段）。
  2. dashboard 开启（带 catch-all）时仍返回 JSON 而非 HTML，验证注册顺序。
  3. 附带无效/过期 token 仍为 200，证明免登录（JWT 不覆盖根路径）。
  4. `POST /welcome` → 405，确认仅 GET 语义。

## runtime.json 形状（以平台约定为准）
```json
{
  "test": ["python3", "-m", "pytest", "-q", "tests/test_experience_welcome.py"],
  "serve": ["<基于仓库实际入口确定的沙箱内启动命令>", "<监听0.0.0.0的参数>", "{port}"]
}
```
> 平台 schema 固定为 test/serve 命令数组；Implement 必须核对真实 CLI 入口并替换示意参数，禁止把占位命令写入 runtime.json。仅运行指定契约测试，不执行全量门禁。

## 回滚要点
- 单文件单 handler：删除 `src/octop/api/app.py` 中 `/welcome` 路由块即完全回滚。
- 无 DB migration、无 config/密钥、无依赖变更、无持久化状态，回滚干净。
- 若已提交：平台执行 `git revert <sha>`；不覆写他人改动。
- 回滚后 `/welcome` 落回 SPA 兜底（dashboard 开）或 404（关），契约测试应失败——反向证明测试有效。
