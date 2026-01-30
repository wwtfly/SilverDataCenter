# SilverDataCenter 项目全局进度看板

> **维护角色**: Architect (架构师) - sdc-infra Worktree
> **更新频率**: 自动化脚本 + Git Hooks 自动更新
> **读取协议**: Claude Code 启动时必读此文件

---

## 进度同步协议 (Progress Synchronization Protocol)

```
Local Update: 任何角色在 Worktree 中执行 BMAD 的 D 动作时，需先更新本地 CLAUDE.md 的 Status 区域。

Global Sync: 更新本地后，通过 Git post-commit hook 自动触发全局进度同步，更新主看板中的角色状态。

Conflict Handling: 如果多角色同时写入全局看板导致冲突，以 Architect (架构师) 角色的汇总逻辑为准。
```

---

## 全局进度看板

```
## 🟢 项目全局看板 (Last Updated: YYYY-MM-DD HH:MM)

### 1. sdc-infra (Architect - 架构师)
- **当前分支**: main
- **BMAD 阶段**: M (Modify) - 正在进行数据库模型设计
- **进度**: 60% (完成: 数据库 Schema 设计, 连接管理)
- **最新动态**: 正在实现 PostgreSQL 数据模型 (policies, generated_contents, citations)

### 2. sdc-collector (Scraper - 采集专家)
- **当前分支**: master
- **BMAD 阶段**: D (Done) - 等待其他角色完成数据模型
- **进度**: 30% (完成: Worktree 初始化, 文档准备)
- **最新动态**: 等待 Architect 完成 storage/models/ 数据模型

### 3. sdc-agent (AI Scientist - AI 专家)
- **当前分支**: master
- **BMAD 阶段**: D (Done) - 等待开始功能开发
- **进度**: 20% (完成: Worktree 初始化, 文档准备, Prompt 模板)
- **最新动态**: Prompt 模板文档已完成

### 4. sdc-qa (QA Engineer - 测试专家)
- **当前分支**: master
- **BMAD 阶段**: D (Done) - 等待开始功能开发
- **进度**: 15% (完成: Worktree 初始化, 测试框架, 合规审计模板)
- **最新动态**: 等待各角色完成基础模块

---
💡 汇总
- 总体进度: 31% (初始化阶段完成)
- 下一步: Architect 开始实现数据模型
```

---

## 项目基本信息

| 项目 | 信息 |
|------|------|
| 项目名称 | SilverDataCenter (中老年健康理财数据中心) |
| 项目类型 | API |
| 项目级别 | Level 3 |
| 当前阶段 | 初始化完成，准备开始功能开发 |
| 开始日期 | 2025-01-30 |

---

## 架构锚点 (Architecture Anchor)

### 核心技术栈快照

| 组件 | 选型 | 版本 | 状态 |
|------|------|------|------|
| LLM | 智谱 GLM-4 | 4.0 | ✓ 已确认 |
| Embedding | 智谱 Embedding | embedding-2 | ✓ 已确认 |
| 向量数据库 | pgvector | 0.2.4 | ✓ 已确认 |
| 关系数据库 | PostgreSQL | 15 | ✓ 已确认 |
| ORM | SQLAlchemy | 2.0 | ✓ 已确认 |
| Web 框架 | FastAPI | 0.104+ | ✓ 已确认 |
| Web 爬虫 | Playwright | 1.40+ | ✓ 已确认 |
| 消息队列 | Redis | 7.0 | ✓ 已确认 |
| 任务编排 | Temporal | 1.5+ | ✓ 已确认 |
| 图片生成 | Pillow | 10.1+ | ✓ 已确认 |

### 核心设计模式

1. **Self-Critic 模式** - 单 Agent 反思循环，而非 Multi-Agent
2. **Registry 模式** - 数据源采集器采用注册表模式
3. **Skill 模式** - AI Agent 能力模块化，可插拔

---

## Worktree 拓扑图

```
SilverDataCenter/
├── .claudestate/             # 项目神经中枢
│   └── PROJECT_STATE.md      # 本文件
├── worktrees/
│   ├── sdc-infra/           # Architect (架构师)
│   │   └── CLAUDE.md
│   ├── sdc-collector/       # Scraper (采集专家)
│   │   └── CLAUDE.md
│   ├── sdc-agent/           # AI Scientist (AI 专家)
│   │   └── CLAUDE.md
│   └── sdc-qa/              # QA Engineer (测试专家)
│       └── CLAUDE.md
└── silverdatacenter/         # 主开发目录 (develop)
```

### Worktree 映射表

| Worktree | 角色 | 分支 | 负责模块 |
|----------|------|------|----------|
| `sdc-infra` | Architect | sdc-infra | storage, workflows, vector, config, api(基础), citation(设计) |
| `sdc-collector` | Scraper | sdc-collector | collectors, utils, citation(落实), api(collect 路由) |
| `sdc-agent` | AI Scientist | sdc-agent | agents, formatters, api(agent 路由) |
| `sdc-qa` | QA Engineer | sdc-qa | tests, guardrails |

---

## 任务看板 (Task Board)

### 已完成 (Done)

| 任务 | 完成日期 | 负责角色 | 说明 |
|------|----------|----------|------|
| 项目初始化 | 2025-01-30 | - | Git 仓库、目录结构、配置文件 |
| Git Worktree 设置 | 2025-01-30 | - | 4 个并行开发 Worktree |
| 测试体系框架 | 2025-01-30 | - | unit/integration 目录结构 |
| 文档结构 | 2025-01-30 | - | 完整项目文档框架 |
| 项目神经中枢 | 2025-01-30 | - | PROJECT_STATE.md + CLAUDE.md |
| 蓝图档案体系 | 2025-01-30 | - | blueprint/ 目录结构 |
| BMAD 执行流程 | 2025-01-30 | - | 各 Worktree 的 BMAD 流程文档 |
| 远程仓库同步 | 2025-01-30 | - | wwtfly/SilverDataCenter.git |
| 自动汇总机制 | 2025-01-30 | - | Git Hooks + 同步脚本 |

### 进行中 (In Progress)

| 任务 | 负责角色 | 开始日期 | 进度 |
|------|----------|----------|------|
| 数据库模型实现 | Architect | - | 0% |

### 待开始 (Todo)

| 任务 | 优先级 | 预计角色 | 依赖 |
|------|--------|----------|------|
| BaseCollector 基类 | 高 | Scraper | storage |
| Agent 基类 | 高 | AI Scientist | - |
| FastAPI 基础架构 | 高 | Architect | - |

---

## 关键决策审计 (Decision Log)

| 决策 | 选择理由 | 日期 | 负责角色 |
|------|----------|------|----------|
| 向量数据库选择 pgvector | 单一数据库，简化 DevOps，降低数据同步复杂度。数据量超过 10 万级后评估迁移到 Milvus | 2025-01-30 | Architect |
| AI Agent 采用 Self-Critic | 单 Agent 反思循环，Token 消耗少，响应快，易调试 | 2025-01-30 | Architect |
| Web 爬虫选择 Playwright | 反爬能力强，支持复杂 JS 渲染，适合官方数据源 | 2025-01-30 | Architect |
| 任务编排选择 Temporal | 可靠性高（100%），支持复杂工作流，状态持久化 | 2025-01-30 | Architect |
| API 框架选择 FastAPI | 性能高（异步），自动文档生成，类型提示原生支持 | 2025-01-30 | Architect |

---

## 里程碑进度

| 里程碑 | 目标 | 计划完成时间 | 状态 |
|--------|------|--------------|------|
| M1 | 数据采集框架和 2 个官方数据源接入 | 2 周 | ⏳ 待开始 |
| M2 | AI Agent 框架和 Self-Critic 工作流 | 4 周 | ⏳ 待开始 |
| M3 | 向量检索和 API 服务开发 | 6 周 | ⏳ 待开始 |
| M4 | 长图生成和 Temporal 工作流 | 8 周 | ⏳ 待开始 |
| M5 | 集成测试和 MVP 上线 | 8 周 | ⏳ 待开始 |

---

## 数据库 Schema 快照

### policies (政策表)
- id (UUID), source, category, title, content, summary, impact, action
- keywords[], publish_time, effective_date, expiry_date, is_urgent
- region_codes (JSONB), national_wide
- fingerprint, quality_score, validated, audit_status
- embedding (vector(1536))

### generated_contents (生成内容表)
- id, content_type, title, content (JSONB)
- audit_status, guardrail_result (JSONB)
- source_data_ids[], agent_info (JSONB), model_used, created_at, published

### citations (溯源表)
- id, source_data_id, source_type, source_title, source_url
- cited_in_content_id, citation_type, quoted_text, created_at

---

## 合并策略

```
各角色分支 → QA 验证 → 合并至 develop → (里程碑合并) → master
           ↑
         sdc-qa

重要：Schema 变更必须由 Architect 优先合并到 develop
```

---

## 自动汇总机制

### 进度同步触发
1. **Git post-commit hook**: 任何 Worktree 提交后自动更新全局看板
2. **sdc-sync.py 脚本**: 手动触发完整同步，生成美观的汇总表
3. **自动汇总指令**: Claude 在 D 阶段后更新 PROJECT_STATE.md

### 同步逻辑
```
触发: Git post-commit hook
  ↓
执行: scripts/sdc-sync.py
  ↓
解析: 读取各 Worktree 的 CLAUDE.md
  ↓
更新: 更新 PROJECT_STATE.md 的全局看板
  ↓
Commit: 自动提交更新
```

---

## 交接记录 (Handover)

### 最近一次交接
- **时间**: 2025-01-30
- **状态**: 自动汇总机制已建立，准备开始并行开发
- **下一步**: Architect 开始实现数据模型

### 待处理问题
- 无

---

## 变更日志

| 日期 | 变更内容 | 负责角色 |
|------|----------|----------|
| 2025-01-30 | 创建 PROJECT_STATE.md，建立项目神经中枢 | Architect |
| 2025-01-30 | 添加 BMAD 执行流程 | Architect |
| 2025-01-30 | 建立蓝图档案体系 | Architect |
| 2025-01-30 | 添加设计亮点记录 | Architect |
| 2025-01-30 | 建立远程仓库同步 | Architect |
| 2025-01-30 | 添加自动汇总机制 (三层方案) | Architect |
