#!/usr/bin/env python3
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

        with open(self.claude_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # 解析 BMAD 阶段
        phase_match = re.search(r'BMAD 阶段.*?\*\s*([A-Z]+)', content)
        if phase_match:
            self.bmad_phase = phase_match.group(1)

        # 解析最新动态
        latest_match = re.search(r'最新动态.*?:\s*(.+)', content)
        if latest_match:
            self.latest_dynamic = latest_match.group(1).strip()

    def get_git_info(self):
        """获取 Git 信息"""
        os.chdir(self.path)
        # 获取当前分支
        result = os.popen('git branch --show-current', 'r', text=True)
        current_branch = result.read().strip()

        # 获取最后提交信息
        result = os.popen(f'git log -1 --pretty=format:"%h|%an|%ad|%s"', 'r', text=True)
        commit_info = result.read().strip().split('|') if result.read() else ["", "", "", ""]

        if len(commit_info) >= 4:
            self.branch = current_branch
            self.latest_commit = {
                'hash': commit_info[0],
                'author': commit_info[1],
                'date': commit_info[2],
                'message': commit_info[3]
            }

    def get_progress(self):
        """解析进度百分比"""
        progress_match = re.search(r'进度.*?[:：]\s*(\d+)%', self.latest_dynamic)
        if progress_match:
            return progress_match.group(1)
        return "0%"

    def format_status(self):
        """格式化状态"""
        phase_map = {
            'B': '✅ Done',
            'M': '🔄 Modify',
            'A': '📝 Add & Test',
            'D': '✅ Done'
        }
        return phase_map.get(self.bmad_phase[0], 'Unknown')

    def format_date(self):
        """格式化日期"""
        if self.latest_commit.get('date'):
            return self.latest_commit['date']
        return '-'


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
        todo_count = sum(1 for wt in self.worktrees if wt.bmad_phase == 'D')

        dashboard = f"""
## 🟢 项目全局看板 (Last Updated: {now})

### 总体进度
- **整体进度**: {overall_progress}%
- **已完成**: {done_count} 个 Worktree
- **进行中**: {in_progress_count} 个 Worktree
- **待开始**: {todo_count} 个 Worktree

---

"""

        # 添加每个 Worktree 的状态
        for i, wt in enumerate(self.worktrees, 1):
            dashboard += f"### {i}. {wt.name} ({wt.role})\n"
            dashboard += f"- **当前分支**: {wt.branch}\n"
            dashboard += f"- **BMAD 阶段**: {wt.format_status()} ({wt.bmad_phase})\n"
            dashboard += f"- **进度**: {wt.get_progress()}\n"
            if wt.latest_dynamic:
                dashboard += f"- **最新动态**: {wt.latest_dynamic}\n"
            dashboard += "\n"

        dashboard += "---\n"
        dashboard += f"💡 操作提示\n"
        dashboard += "- 运行 `python scripts/sdc-sync.py --update` 更新全局看板\n"
        dashboard += "- 运行 `git log --oneline -5` 查看最近提交\n"
        dashboard += "- 运行 `git worktree list` 查看 Worktree 状态\n"

        return dashboard

    def update_global_manifest(self):
        """更新全局看板"""
        os.chdir(self.project_path)
        manifest_file = Path(".claudestate/PROJECT_STATE.md")

        # 更新全局进度看板部分
        dashboard = self.render_dashboard()

        # 读取原文件内容
        with open(manifest_file, 'r', encoding='utf-8') as f:
            original_content = f.read()

        # 替换全局进度看板部分
        pattern = r'## 🟢 项目全局看板.*?Last Updated:.*?(?=\n## ---|$)'
        new_content = re.sub(pattern, dashboard, original_content, flags=re.DOTALL, count=1)

        with open(manifest_file, 'w', encoding='utf-8') as f:
            f.write(new_content)

        print("✓ 全局进度看板已更新")
        print("\n更新后的看板:")
        print(dashboard)


def main():
    """主函数"""
    project_path = Path(__file__).parent.parent

    dashboard = ProjectDashboard(project_path)
    dashboard.load_worktrees()
    dashboard.render_dashboard()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == '--update':
        dashboard = ProjectDashboard(Path(__file__).parent.parent)
        dashboard.load_worktrees()
        dashboard.update_global_manifest()
    else:
        dashboard = ProjectDashboard(Path(__file__).parent.parent)
        dashboard.render_dashboard()
