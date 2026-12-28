# 03 Implement — 原生 GET /welcome

## 改动文件
- `src/octop/api/app.py:144` — 在 `build_app()` 内、ACME challenge 路由之后、SPA 兜底路由之前注册原生路由：
  ```python
  @app.get("/welcome", include_in_schema=False)
  async def welcome() -> dict[str, str]:
      return {"message": "welcome"}
  ```
  FastAPI 自动序列化 `dict` 为 `application/json`。`/welcome` 不以 `/api/` 开头，天然绕过 jwt_auth 与 setup_lockdown 两道中间件，免登录。注册顺序早于 `@app.get("/{full_path:path}")`，不会被 SPA 兜底吞掉。
- `tests/test_experience_welcome.py`（新增）— 契约测试：用最小 stub 构建 `build_app()`，通过 `TestClient` 断言 200、`application/json`、响应体 `{"message":"welcome"}`、无需 Authorization 头。
- `README.md:91` — 在 “Server & auth” 增加接口说明：`GET /welcome` → 200 `application/json` `{"message":"welcome"}`，无需鉴权。
- `.wally/experiences/a3122aa6-4fac-4572-90c5-7c53118f0539/runtime.json`（新增）— 平台运行契约：
  ```json
  {
    "test": ["python3", "-m", "pytest", "-q", "tests/test_experience_welcome.py"],
    "serve": ["octop", "run", "--host", "0.0.0.0", "--port", "{port}"]
  }
  ```

## 环境准备
- 仓库无 `.venv`，按 `pyproject.toml` 用 `uv sync --frozen --no-install-package evdev` 在 `/workspace/.venv` 安装项目与 dev 依赖。
- `evdev` 因缺少内核头文件无法本地编译，且 pynput/evdev 不参与本路由与测试链路，故在同步时省略；其余依赖完整安装。

## 测试命令与结果
命令（仅契约测试文件）：
```
PATH=/workspace/.venv/bin:$PATH python -m pytest -q tests/test_experience_welcome.py
```
结果：
```
..                                                                       [100%]
2 passed, 1 warning in 4.33s
```
- 2 个用例全部通过；唯一告警为 `asyncio_mode` 配置项未识别（与同步测试无关，不影响结果）。

## 未改动
- 中间件白名单、i18n、DB/migration/schema、前端源码与构建产物、`pyproject.toml` 均未改动。

## 回滚
- 删除 `src/octop/api/app.py` 中的 `/welcome` 处理函数；删除新增的测试文件与 `runtime.json`；撤回 README 该行。无数据库、配置或前端产物残留。
