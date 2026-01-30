#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SDC 同步脚本 - 自动汇总各 Worktree 的 BMAD 进度

功能：
1. 遍历所有 worktrees/ 目录
2. 读取每个目录下的 CLAUDE.md
3. 执行 git branch 获取当前活动分支名
4. 执行 git log 获取最后提交信息
5. 输出美观的汇总表

使用方法：
    python scripts/sdc-sync.py              # 查看汇总
    python scripts/sdc-sync.py --update      # 更新全局看板
"""

import os
import re
import sys
import json
from datetime import datetime
from pathlib import Path


class WorktreeStatus:
    """Worktree 状态类"""

    def __init__(self, name, role, path):
        self.name = name
        self.role = role
        self.path = Path(path)
        self.claude_file = self.path / "CLAUDE.md"
        self.status = "Unknown"
        self.branch = "Unknown"
        self.bmad_phase = "Unknown"
        self.latest_commit = {}
        self.latest_dynamic = ""

    def parse_claude_md(self):
        """解析 CLAUDE.md 文件"""
        if not self.claude_file.exists():
            return

        try:
            with open(self.claude_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # 解析 BMAD 阶段
            phase_match = re.search(r'BMAD\s*?\*([A-Z]+)', content)
            if phase_match:
                self.bmad_phase = phase_match.group(1)

            # 解析最新动态
            latest_match = re.search(r'最新动态.*?:\s*(.+)', content)
            if latest_match:
                self.latest_dynamic = latest_match.group(1).strip()

        except Exception as e:
            print(f"Warning: Failed to parse {self.claude_file}: {e}")

    def get_git_info(self):
        """获取 Git 信息"""
        os.chdir(self.path)

        # 获取当前分支
        try:
            result = os.popen('git branch --show-current', 'r', text=True)
            current_branch = result.read().strip()
        except Exception as e:
            current_branch = ""

        # 获取最后提交信息
        try:
            result = os.popen('git log -1 --pretty=format:"%h|%an|%ad|%s"', 'r', text=True)
            commit_info = result.read().strip() if result else ""
            if commit_info:
                parts = commit_info.split("|")
                if len(parts) >= 4:
                    self.branch = current_branch
                    self.latest_commit = {
                        'hash': parts[0],
                        'author': parts[1],
                        'date': parts[2],
                        'message': parts[3]
                    }
        except Exception as e:
            print(f"Warning: Failed to get git info for {self.name}: {e}")

    def get_progress(self):
        """解析进度百分比"""
        progress_match = re.search(r'进度.*?[:：]\s*(\d+)%', self.latest_dynamic)
        if progress_match:
            return progress_match.group(1)
        return "0%"

    def format_status(self):
        """格式化状态"""
        phase_map = {
            'B': '✓ Done',
            'M': '🔄 Modify',
            'A': '➕ Add & Test',
            'D': '✅ Done'
        }
        return phase_map.get(self.bmad_phase[0], 'Unknown')


class ProjectDashboard:
    """项目看板类"""

    def __init__(self, project_path):
        self.project_path = Path(project_path)
        self.worktrees_dir = self.project_path / "worktrees"
        self.worktrees = []

    def load_worktrees(self):
        """加载所有 Worktree"""
        if not self.worktrees_dir.exists():
            return []

        worktree_configs = {
            'sdc-infra': {'name': 'sdc-infra', 'role': 'Architect (架构师)'},
            'sdc-collector': {'name': 'sdc-collector', 'role': 'Scraper (采集专家)'},
            'sdc-agent': {'name': 'sdc-agent', 'role': 'AI Scientist (AI 专家)'},
            'sdc-qa': {'name': 'sdc-qa', 'role': 'QA Engineer (测试专家)'},
        }

        for wt_name, config in worktree_configs.items():
            wt_path = self.worktrees_dir / wt_name
            if wt_path.exists() and wt_path.is_dir():
                wt = WorktreeStatus(wt_name, config['role'], wt_path)
                wt.parse_claude_md()
                wt.get_git_info()
                self.worktrees.append(wt)

    def calculate_overall_progress(self):
        """计算总体进度"""
        if not self.worktrees:
            return 0

        total_progress = 0
        for wt in self.worktrees:
            progress = wt.get_progress()
            total_progress += int(progress)
            return total_progress // len(self.worktrees)

    def render_dashboard(self):
        """渲染看板"""
        os.chdir(self.project_path)
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        overall_progress = self.calculate_overall_progress()

        # 计算 Done/In Progress/Todo 数量
        done_count = sum(1 for wt in self.worktrees if wt.bmad_phase in ['B', 'D'])
        in_progress_count = sum(1 for wt in self.worktrees if wt.bmad_phase == 'M')
        todo_count = sum(1 for wt in self.worktrees if wt.bmad_phase == 'A')

        dashboard = f"""
## 🟢 项目全局看板 (Last Updated: {now})

### 整体进度
- **整体进度**: {overall_progress}%
- **已完成**: {done_count} 个 Worktree
- **进行中**: {in_progress_count} 个 Worktree
- **待开始**: {todo_count} 个 Worktree
---

"""

        # 添加每个 Worktree 的状态
        for i, wt in enumerate(self.worktrees):
            dashboard += f"### {i}. {wt.name} ({wt.role})\n"
            dashboard += f"- **当前分支**: {wt.branch}\n"
            dashboard += f"- **BMAD 阶段**: {wt.format_status()} ({wt.bmad_phase})\n"
            dashboard += f"- **进度**: {wt.get_progress()}\n"
            if wt.latest_dynamic:
                dashboard += f"- **最新动态**: {wt.latest_dynamic}\n"
            dashboard += "\n"

        dashboard += "---\n"

        dashboard += f"""---
### 💡 操作提示

查看最近提交：
```bash
git log --oneline -5
```

更新全局看板：
```bash
python scripts/sdc-sync.py --update
```

查看详细状态：
```bash
cd worktrees/sdc-infra
cat CLAUDE.md
```

---
## 交接记录 (Handover)

### 最近一次交接
- **时间**: 2025-01-30
- **状态**: 自动汇总系统已建立
- **下一步**: 开始具体功能开发

### 待处理问题
- 无

---

## 变更日志

| 日期 | 变更内容 |
|------|----------|
| 2025-01-30 | 创建同步脚本 | Claude Code |
| 2025-01-30 | 添加 BMAD 执行流程到各 CLAUDE.md | Claude Code |
"""