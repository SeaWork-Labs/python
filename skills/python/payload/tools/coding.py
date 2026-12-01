"""
编程进阶模块：项目脚手架、README 生成、单元测试模板、API 路由示例、代码审查清单、复杂度统计、git 速查、依赖解析。
"""
from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional

SCAFFOLDS = {
    "python": ["app.py", "requirements.txt", "README.md", "src/__init__.py", "tests/", ".gitignore"],
    "python_package": ["pyproject.toml", "src/pkg/__init__.py", "src/pkg/core.py", "tests/test_core.py", "README.md"],
    "web_fastapi": ["app/main.py", "app/models.py", "app/schemas.py", "app/routers/", "requirements.txt", "README.md"],
    "cli": ["cli.py", "requirements.txt", "README.md", "tests/"],
    "js_node": ["index.js", "package.json", "README.md", "src/", "test/"],
}


def project_scaffold(language: str = "python", project_type: str = "python") -> Dict[str, Any]:
    """项目目录脚手架模板。language/python、python_package、web_fastapi、cli、js_node。"""
    key = project_type if project_type in SCAFFOLDS else language
    files = SCAFFOLDS.get(key)
    if not files:
        return {"ok": False, "error": "可用类型: " + "、".join(SCAFFOLDS)}
    return {"language": language, "type": project_type, "scaffold": files,
            "tip": "按需创建空文件与占位内容后即可开始开发。"}


def readme_generator(name: str, description: str = "", usage: str = "",
                     features: Optional[List[str]] = None) -> str:
    """生成 README（Markdown）。"""
    lines = [f"# {name}", "", description or "（项目一句话简介）", "",
             "## 特性", ""]
    for f in (features or ["（特性1）", "（特性2）"]):
        lines.append(f"- {f}")
    lines += ["", "## 安装", "", "```bash", "# 安装命令", "```", "", "## 使用", "",
              "```bash", usage or "# 用法示例", "```", "", "## License", ""]
    return "\n".join(lines)


def unit_test_template(function_name: str, params: str = "",
                       expected: str = "") -> str:
    """生成 pytest 单元测试模板。"""
    return (
        f"import pytest\nfrom src import {function_name}\n\n\n"
        f"def test_{function_name}():\n"
        f"    result = {function_name}({params or '...'})\n"
        f"    assert result == {expected or 'expected'}\n\n\n"
        f"# 边界/异常用例\n"
        f"def test_{function_name}_edge():\n"
        f"    with pytest.raises(Exception):\n"
        f"        {function_name}(...)\n"
    )


def api_route_example(method: str = "POST", path: str = "/items",
                      body: str = "") -> str:
    """生成 FastAPI 路由示例。"""
    field_def = body or "field"
    return (
        "from fastapi import FastAPI\n"
        "from pydantic import BaseModel\n"
        "from typing import Optional\n\n"
        "app = FastAPI()\n\n"
        "class Req(BaseModel):\n"
        "    " + field_def + ": str = \"\"\n\n"
        "@app.post('" + path + "')\n"
        "def handler(req: Req):\n"
        "    return {\"ok\": True, \"received\": req}\n"
    )


def code_review_checklist(language: str = "python") -> Dict[str, Any]:
    """代码审查清单。"""
    base = ["可读性：命名清晰、单一职责", "健壮性：异常处理、边界条件",
            "性能：避免明显低效", "安全：无注入/XSS/敏感信息硬编码",
            "一致性：风格统一", "测试：关键路径有测试覆盖"]
    if language.lower() == "python":
        base.append("类型：优先类型注解；避免可变默认参数")
        base.append("资源：文件/连接用完即关（with/close）")
    elif language.lower() in ("js", "javascript", "ts", "typescript"):
        base.append("异步：避免回调地狱，正确处理 Promise")
        base.append("依赖：避免多余依赖与过大包体")
    return {"language": language, "checklist": base}


def complexity_stats(code: str) -> Dict[str, Any]:
    """简单复杂度/规模统计：行数、函数数、圈复杂度估算。"""
    if not code:
        return {"ok": False, "error": "代码为空"}
    lines = code.splitlines()
    code_lines = [l for l in lines if l.strip() and not l.strip().startswith("#")]
    funcs = re.findall(r"^\s*(?:def|async def|function)\s+\w+", code, re.M)
    branches = len(re.findall(r"\b(if|elif|for|while|case|catch)\b", code))
    return {"total_lines": len(lines), "code_lines": len(code_lines),
            "functions": len(funcs), "branch_estimate": branches}


def git_cheatsheet() -> Dict[str, Any]:
    """git 常用命令速查。"""
    return {
        "常用": {"初始化": "git init", "状态": "git status", "提交": "git add . && git commit -m \"msg\"",
                 "推送": "git push", "拉取": "git pull", "分支": "git checkout -b <name>"},
        "回退": {"暂存区退回": "git reset HEAD <file>", "撤销修改": "git checkout -- <file>",
                 "回退提交": "git reset --hard <commit>"},
        "查看": {"日志": "git log --oneline", "差异": "git diff", "远端": "git remote -v"},
    }


def dependency_check(requirements_text: str) -> Dict[str, Any]:
    """解析 requirements 文本，标注主/次版本与注释。"""
    pkgs = []
    for line in requirements_text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        pkgs.append({"spec": line})
    return {"packages": pkgs, "count": len(pkgs),
            "tip": "建议锁定主版本（如 pkg>=1,<2）；第三方库以官方文档为准。"}
