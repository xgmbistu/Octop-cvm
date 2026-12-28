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
| 测试环境 / 临时资源 | ✅ 已释放（本地进程内测试，无持久测试环境或临时资源；未执行部署） |

### 0.2 交付前核对
| 检查项 | 是否完成 |
|--------|---------|
| 00-overview.md 与阶段产物已更新 | ✅（00-overview.md、01-clarify.md、02-plan.md、03-implement.md 已落盘并更新至 03 实施完成） |
| 测试与审查结论已记录 | ✅（UT Red 10 failed → Green 10 passed，路由增量覆盖率 100%；增量 CR 通过；03-implement.md 已记录） |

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
>
> 本步骤仅产出 `06-review-commit.md`，不执行 `git add` / `git commit` / `git push`，不创建 MR；平台将在本步骤结束后把分支 `feature/issue-154` squash 为单个 commit 并创建 MR。

## 2. 整理提交并更新已有 MR

- 压缩多个提交时，单独调用 `git -C <仓库绝对路径> reset --soft <基线完整 SHA>`。确认后检查暂存内容并生成新的交付提交。
- 单独调用 `git -C <仓库绝对路径> ls-remote --heads origin refs/heads/<工作分支>` 查询远端旧 SHA。
- 单独调用 `git -C <仓库绝对路径> push --no-follow-tags --recurse-submodules=no --force-with-lease=refs/heads/<工作分支>:<远端旧 SHA> origin <当前 HEAD 完整 SHA>:refs/heads/<工作分支>`，核对确认卡上的工作分支以及变更前后的提交。
- Bash 工具调用前将占位参数替换为实际值。远端旧 SHA 为空时，使用普通推送创建工作分支。远端已经变化时，先检查差异，再重新发起确认。

> 本次为新建工作分支 `feature/issue-154` 的首次交付，无已有 MR，无需压缩历史提交；按 §1 步骤由平台 squash 后创建 MR。

## 3. 本次实际 Commit

### commit message
```
feat(api): add wally-test HTTP probe endpoint

Add a stateless GET /api/wally-test endpoint that validates the required
name query parameter (1-64 chars of [A-Za-z0-9_-]) and returns the echo
with an RFC 3339 UTC timestamp for HTTP call-chain verification. Expose
the endpoint publicly like /api/health, add the INVALID_PARAMETER error
code with localized messages, cover the contract with tests, and update
the API documentation.

--story=ISS-154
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

### 变更文件清单
| 文件/组件 | 分支 | 说明 |
|-----------|------|------|
| `src/octop/api/routers/wally_test.py` | `feature/issue-154` | 新增 `GET /api/wally-test` Handler：校验 `name`（1–64 位 `[A-Za-z0-9_-]`），返回 `{echo, timestamp}`（RFC 3339 UTC）与 `WallyTestResponse` 模型 |
| `src/octop/api/app.py` | `feature/issue-154` | 在 `/api` 下挂载 `wally_test.router`，复用 `health` OpenAPI tag |
| `src/octop/api/deps.py` | `feature/issue-154` | 将 `/api/wally-test` 加入 JWT 免鉴权白名单（与 `/api/health` 同级） |
| `src/octop/api/middleware/setup_lockdown.py` | `feature/issue-154` | 初始化前锁定期间放行 `/api/wally-test` |
| `src/octop/infra/errors.py` | `feature/issue-154` | 追加 `ErrorCode.INVALID_PARAMETER`（HTTP 400），不改动既有错误码 |
| `src/octop/i18n/en.json` | `feature/issue-154` | 新增 `errors.INVALID_PARAMETER` 英文错误文案（含 `name` 约束说明） |
| `src/octop/i18n/zh.json` | `feature/issue-154` | 新增 `errors.INVALID_PARAMETER` 中文错误文案，与 `en` 键树同步 |
| `dashboard/src/locales/en.json` | `feature/issue-154` | 同步 `apiErrors.INVALID_PARAMETER` 英文前端错误文案 |
| `dashboard/src/locales/zh.json` | `feature/issue-154` | 同步 `apiErrors.INVALID_PARAMETER` 中文前端错误文案 |
| `src/octop/api/openapi_meta.py` | `feature/issue-154` | 公共接口说明中补充 `/api/wally-test` |
| `docs/api.md` | `feature/issue-154` | 权威 API 文档补充公共接口列表与 `/wally-test` 路由契约 |
| `.wally/docs/apis/index.md` | `feature/issue-154` | 接口索引新增 `/api/wally-test` 行及公共接口约定 |
| `.wally/docs/apis/wally-test.md` | `feature/issue-154` | 新增 `wally-test` 契约页（请求、响应、错误码、调用行为与验证证据） |
| `tests/unit/api/test_wally_test.py` | `feature/issue-154` | 新增 10 个用例：正常返回、1/64 边界、缺失/空/65 字符/非法字符/Unicode、公共访问、405；路由增量覆盖率 100% |

### MR 信息
| 组件 | MR 链接 |
|------|---------|
| xgmbistu-Octop-cvm | 无（本步骤不创建 MR，由平台在 squash 后创建并回填） |

---

## 反例与原则

❌ 一个 MR 塞多个不相关 commit
❌ subject 写成中文 / 大写开头 / 超过 50 字符 / 以句号结尾
❌ 直接 --force 推送
✅ commit message 精炼准确，body 说明 why + what
✅ 变更清单与 commit 内容一一对应

---

## 完成标志

- [x] 前置条件核对完成（环境释放 / 产物与测试核对）
- [x] commit message 规范（type/scope/subject/body 齐全）
- [x] 一个 MR 一个 commit
- [x] 变更文件清单完整
- [ ] MR 已创建并记录链接（由平台在提交后创建并回填）
<!-- /sop-section:commit -->
