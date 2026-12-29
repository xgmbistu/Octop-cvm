# 03. Implement + UT + Docs

## Project rules

- 已读取 `.wally/rules/README.md`（只有目录说明，没有额外规则）、`.wally/stages/03-implement/standard.md`（没有指定命令或阈值）、`AGENTS.md`。
- 本环境没有 `.wally/plans/`，也没有 01-clarify.md、02-plan.md。实施依据是提示中的技术方案，所以新建了本目录 `ISS-2-wally-test`。

## Actual changes and Plan deviations

方案中“待确认”的项按现有约定定稿：

- 路由：`POST /api/wally-test`。所有路由都挂在 `/api` 下（`app.py` 的 `_mount_routers`）。
- 响应：成功返回 `{echo, timestamp}`，与 `health.py` 一样直接返回 dict。失败返回项目的 `{error:{code,message,details}}` 信封，状态码 400。
- 新增错误码 `ErrorCode.WALLY_TEST_INVALID`（400），并补充 en/zh i18n，因为 `tests/unit/i18n/test_errors.py` 要求每个错误码都有文案。
- 鉴权：使用 `Depends(current_user)`，不加入 JWT 豁免名单。
- 415：未单独处理，请求体按原始字节解析，非法 JSON 一律返回 400。
- 不使用 pydantic body，目的是所有非法输入都返回 400，而不是 FastAPI 默认的 422。

改动文件：

- 新增 `src/octop/api/routers/wally_test.py`
- 修改 `src/octop/api/app.py`（导入并挂载）
- 修改 `src/octop/infra/errors.py`
- 修改 `src/octop/i18n/en.json`、`src/octop/i18n/zh.json`
- 修改 `docs/api.md`
- 新增 `tests/integration/test_wally_test_api.py`

## Red -> Green -> Refactor

- 已先写测试再写实现。测试覆盖：合法请求并 trim；缺参、空串、纯空格、超长、数字类型、非对象 body；非法 JSON；长度恰为 128；DELETE 返回 405；未鉴权返回 401。
- **未能执行**。沙箱里没有安装 httpx、fastapi，`uv run --offline` 因缺少 playwright wheel 失败。红灯和绿灯都没有看到，结果**未验证**。
- 未做重构，因为是新增代码。

## UT and incremental coverage

未验证。测试无法运行，没有覆盖率数据。

## Defect regression (when applicable)

不适用。

## Docs

已在 `docs/api.md` 接口表新增一行。curl 示例：

    curl -i -X POST "http://HOST:PORT/api/wally-test" \
      -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
      -d '{"message":"hello"}'

非法请求返回 400 和 `WALLY_TEST_INVALID`，`DELETE` 返回 405。

## Incremental CR

- 响应只回显 trim 后且不超过 128 字符的输入；错误信息只含固定原因，不拼接用户输入。
- 没有数据读写，没有新增依赖。
- 遗留风险：测试和 lint 均未运行；无 token 返回 401 与 DELETE 返回 405 是按框架默认行为推断的，未实际确认。

## Completion conclusion

- TDD：测试先于实现，但**未验证**。
- 覆盖率：未验证。
- Docs：已更新。
- CR：已自查。
- 需要在依赖齐全的环境里运行 `pytest tests/integration/test_wally_test_api.py tests/unit/i18n/test_errors.py`，通过后才能进入 Deploy。

## Knowledge evidence

没有召回知识库条目。读取的代码：`app.py`、`routers/health.py`、`deps.py`、`infra/errors.py`、`i18n/*.json`、`tests/integration/conftest.py`、`tests/support/auth.py`。
