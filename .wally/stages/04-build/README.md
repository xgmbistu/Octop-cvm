# 04 Build · 构建与产物校验

- 在已交付的 Git 提交上执行构建。开始前检查 make、uv、Node.js 和 npm。
- 运行 `make build`，构建前端和 Python wheel。
- 命令退出码为 0 且构建产物生成后，记录提交 SHA 和产物位置，再进入 05 IT。
- 依赖缺失或构建失败时，记录具体错误并停在 04。
- 如需使用 Docker Compose 启动验证环境，由具备 Docker 和 Compose 的专用 runner 执行。

## 知识库动作

- 读取 `.wally/project.md` 绑定的部署执行规范及相关运维文档；若环境或部署方式有新事实，回写权威文档。

## 自定义扩展

- 项目级构建部署配置可写入同目录 `config.json`（优先于顶层 `.wally/config.json`）；未配置 `config.json` 时自动回退读取同目录非空 `standard.md`；额外规则放同目录 `*.md` 或 `rules/*.md`；如需本步专属 Skill 可在同目录建 `skills/<name>/SKILL.md`。
- 共享委托 Skill `.wally/skills/wally-open-cli/SKILL.md` 在 02–06 阶段可用（按需触发 `wally-open-cli` 委托测试或查询/管理托管任务）。
