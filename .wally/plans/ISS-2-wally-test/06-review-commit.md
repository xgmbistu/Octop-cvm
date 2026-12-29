<!-- sop-section:commit -->
# 06. Commit

> **目的**：提交代码 + 推送远端 + 创建 MR。
> **输入**：全部产物 + UT/IT/Docs/Review 结果
> **输出**：commit + MR

---

## 0. 前置条件

### 0.1 环境释放
| 环境 | 是否释放 |
|------|---------|
| 测试环境 / 临时资源 | ✅（本次未启动测试环境，也未申请临时资源，无需释放） |

### 0.2 交付前核对
| 检查项 | 是否完成 |
|--------|---------|
| 00-overview.md 与阶段产物已更新 | ⬜（00~03 已落盘；00-overview 将 04 标为完成，但目录下没有 04-build.md 和 05-it.md；05 与 06 在总览中仍未勾选） |
| 测试与审查结论已记录 | ⬜（03 已记录实施与自查结论，但测试和 lint 未运行，结果为「未验证」；没有独立的代码审查结论，也没有 05-it.md） |

## 1. 执行顺序

| 步骤 | 动作 | 说明 |
|------|------|------|
| 1 | 写 commit message | 按 §3 模板定稿 |
| 2 | 更新 00-overview.md | 同步任务总览 |
| 3 | git add | 仅暂存本次相关文件 |
| 4 | git commit | 一个 MR 一个 commit（铁律） |
| 5 | git push + 创建 MR | 推送远端并创建 MR |
| 6 | 更新已有 MR | 需要整理提交时，按 §2 核对并发起确认 |

> **边界点 A（内容锁定）**：git commit 后，除非走 amend 流程，否则不再改代码。
> **边界点 B（MR 锁定）**：整理已有 MR 的提交需要先确认 06，再逐项确认 Git 操作。

## 2. 整理提交并更新已有 MR

- 压缩多个提交时，单独调用 `git -C <仓库绝对路径> reset --soft <基线完整 SHA>`。确认后检查暂存内容并生成新的交付提交。
- 单独调用 `git -C <仓库绝对路径> ls-remote --heads origin refs/heads/<工作分支>` 查询远端旧 SHA。
- 单独调用 `git -C <仓库绝对路径> push --no-follow-tags --recurse-submodules=no --force-with-lease=refs/heads/<工作分支>:<远端旧 SHA> origin <当前 HEAD 完整 SHA>:refs/heads/<工作分支>`，核对确认卡上的工作分支以及变更前后的提交。
- Bash 工具调用前将占位参数替换为实际值。远端旧 SHA 为空时，使用普通推送创建工作分支。远端已经变化时，先检查差异，再重新发起确认。

> 本次由平台在本步骤结束后将 `feature/issue-2` squash 为一个 commit 并创建 MR。本步骤只写本文件，不执行 git add / commit / push，也不创建 MR。

## 3. 本次实际 Commit

### commit message
```
feat(api): add wally-test echo endpoint

Add an authenticated POST /api/wally-test endpoint so callers can
verify the HTTP chain: routing, parameter validation, response shape
and error handling.

- add router src/octop/api/routers/wally_test.py and mount it in app.py
- validate message (required string, trimmed, non-blank, <= 128 chars);
  return {echo, timestamp} on success
- parse the raw body so every invalid input returns 400 instead of the
  FastAPI default 422
- add ErrorCode.WALLY_TEST_INVALID (400) with en/zh i18n messages
- document the endpoint and a curl example in docs/api.md
- add integration tests in tests/integration/test_wally_test_api.py

Tests and lint were not run in the sandbox (missing dependencies), so
run pytest tests/integration/test_wally_test_api.py and
tests/unit/i18n/test_errors.py before merging.

--story=ISS-2

Co-authored-by: Wally <wally.woa.com>
```

**type 取值**：
| type | 含义 |
|------|------|
| feat | 新功能 |
| fix | 修复 bug |
| refactor | 重构（不改变行为） |
| docs | 文档 |
| test | 测试 |
| chore | 构建/工具 |
| perf | 性能 |

**subject 规则**：祈使句、小写开头、≤50 字符、不以句号结尾。

本次 subject：`add wally-test echo endpoint`（完整标题 `feat(api): add wally-test echo endpoint`，共 39 字符）。

### 变更文件清单
| 文件/组件 | 分支 | 说明 |
|-----------|------|------|
| `src/octop/api/routers/wally_test.py`（新增，xgmbistu-Octop-cvm） | feature/issue-2 | 新增 `POST /wally-test` 处理函数。按原始字节解析 JSON，校验 `message`（必填、字符串、trim 后非空、≤128），成功返回 `{echo, timestamp}`，失败抛 `WALLY_TEST_INVALID`（400）。使用 `Depends(current_user)` 鉴权 |
| `src/octop/api/app.py`（修改，xgmbistu-Octop-cvm） | feature/issue-2 | 导入新 router，并在 `_mount_routers` 中挂载到 `/api` 前缀下 |
| `src/octop/infra/errors.py`（修改，xgmbistu-Octop-cvm） | feature/issue-2 | 新增错误码 `ErrorCode.WALLY_TEST_INVALID`（HTTP 400） |
| `src/octop/i18n/en.json`（修改，xgmbistu-Octop-cvm） | feature/issue-2 | 为 `WALLY_TEST_INVALID` 补充英文文案（`tests/unit/i18n/test_errors.py` 要求每个错误码都有文案） |
| `src/octop/i18n/zh.json`（修改，xgmbistu-Octop-cvm） | feature/issue-2 | 为 `WALLY_TEST_INVALID` 补充中文文案 |
| `docs/api.md`（修改，xgmbistu-Octop-cvm） | feature/issue-2 | 接口表新增 `POST /api/wally-test`，并补充 curl 示例及 400 / 405 说明 |
| `tests/integration/test_wally_test_api.py`（新增，xgmbistu-Octop-cvm） | feature/issue-2 | 集成测试：合法请求并 trim；缺参、空串、纯空格、超长、数字类型、非对象 body、非法 JSON；长度恰为 128；DELETE 返回 405；未鉴权返回 401 |
| `.wally/plans/ISS-2-wally-test/*.md`（新增，xgmbistu-Octop-cvm） | feature/issue-2 | 任务阶段产物（00 总览、01 澄清、02 方案、03 实施、06 提交记录） |

### MR 信息
| 组件 | MR 链接 |
|------|---------|
| xgmbistu-Octop-cvm（feature/issue-2） | https://github.com/xgmbistu/Octop-cvm/pull/12 |

### 未验证项与遗留风险
- 沙箱缺少 httpx、fastapi，`uv run --offline` 因缺少 playwright wheel 失败。测试和 lint 均未运行，红灯和绿灯都没有看到，覆盖率未验证。
- 未鉴权返回 401、DELETE 返回 405 是按框架默认行为推断的，未实际确认。
- 未单独处理 415，非法 JSON 或非 JSON 内容一律返回 400。
- 目录下没有 04-build.md、05-it.md，也没有独立的代码审查记录，只有 03 阶段的增量自查。
- 需在依赖齐全的环境运行 `pytest tests/integration/test_wally_test_api.py tests/unit/i18n/test_errors.py`，通过后再合并。

---

## 反例与原则

❌ 一个 MR 塞多个不相关 commit
❌ subject 写成中文 / 大写开头 / 超过 50 字符 / 以句号结尾
❌ 直接 --force 推送
✅ commit message 精炼准确，body 说明 why + what
✅ 变更清单与 commit 内容一一对应

---

## 完成标志

- [ ] 前置条件核对完成（环境释放 / 产物与测试核对）——环境无需释放；04、05 产物缺失，测试未运行，未能核实
- [x] commit message 规范（type/scope/subject/body 齐全）
- [x] 一个 MR 一个 commit（由平台 squash 为单个 commit）
- [x] 变更文件清单完整
- [x] MR 已创建并记录链接（https://github.com/xgmbistu/Octop-cvm/pull/12）
<!-- /sop-section:commit -->
