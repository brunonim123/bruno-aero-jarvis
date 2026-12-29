"""Small, explicit allow-list of safe local assistant tools.

No shell execution, arbitrary Python, or unrestricted file access. Web search is explicit and public.
"""

from __future__ import annotations

import ast
from ddgs import DDGS
import psutil
import math
import operator
import platform
from datetime import datetime, timezone
from typing import Any

from .skills import list_skills, load_skill
from .documents import search_documents
from .desktop import open_application, open_website
from . import desktop_pilot

_ALLOWED_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_ALLOWED_UNARYOPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _calculate_node(node: ast.AST) -> float | int:
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        value = node.value
    elif isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINOPS:
        left, right = _calculate_node(node.left), _calculate_node(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 12:
            raise ValueError("Exponent is too large.")
        value = _ALLOWED_BINOPS[type(node.op)](left, right)
    elif isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARYOPS:
        value = _ALLOWED_UNARYOPS[type(node.op)](_calculate_node(node.operand))
    else:
        raise ValueError("Only basic arithmetic is supported.")
    if not isinstance(value, (int, float)) or not math.isfinite(value) or abs(value) > 1e100:
        raise ValueError("Calculation result is outside the supported range.")
    return value


def calculate(expression: str) -> dict[str, Any]:
    if len(expression) > 160:
        raise ValueError("Expression is too long.")
    tree = ast.parse(expression, mode="eval")
    result = _calculate_node(tree.body)
    return {"expression": expression, "result": result}


def local_time() -> dict[str, str]:
    now = datetime.now().astimezone()
    return {
        "local": now.isoformat(timespec="seconds"),
        "timezone": str(now.tzinfo),
        "utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def search_web(query: str) -> dict[str, Any]:
    clean = query.strip()
    if not clean or len(clean) > 300:
        raise ValueError("Search query must contain 1 to 300 characters.")
    results = DDGS(timeout=10).text(clean, max_results=5)
    return {
        "query": clean,
        "results": [
            {
                "title": item.get("title", ""),
                "url": item.get("href", ""),
                "snippet": item.get("body", ""),
            }
            for item in results
        ],
    }

def system_info() -> dict[str, str]:
    info = {
        "operating_system": platform.platform(),
        "python": platform.python_version(),
        "architecture": platform.machine(),
        "processor": platform.processor() or "Not reported",
        "logical_cpu_count": str(psutil.cpu_count(logical=True) or "Unknown"),
        "cpu_load_percent": str(psutil.cpu_percent(interval=0.2)),
        "memory_total_gb": str(round(psutil.virtual_memory().total / (1024 ** 3), 1)),
        "memory_used_percent": str(psutil.virtual_memory().percent),
    }
    try:
        import pynvml

        pynvml.nvmlInit()
        try:
            if pynvml.nvmlDeviceGetCount() > 0:
                handle = pynvml.nvmlDeviceGetHandleByIndex(0)
                memory = pynvml.nvmlDeviceGetMemoryInfo(handle)
                utilisation = pynvml.nvmlDeviceGetUtilizationRates(handle)
                name = pynvml.nvmlDeviceGetName(handle)
                if isinstance(name, bytes):
                    name = name.decode("utf-8", errors="replace")
                info.update({
                    "gpu_name": str(name),
                    "gpu_vram_total_gb": str(round(memory.total / (1024 ** 3), 1)),
                    "gpu_vram_used_percent": str(round(memory.used / memory.total * 100, 1)),
                    "gpu_utilization_percent": str(utilisation.gpu),
                })
        finally:
            pynvml.nvmlShutdown()
    except Exception:
        info["gpu_status"] = "NVIDIA telemetry unavailable"
    return info

TOOL_SPECS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "pilot_screenshot",
            "description": "Capture the current desktop so you can visually inspect it. Use this before deciding where to click.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "pilot_elements",
            "description": "List named buttons, text fields, links, tabs and other accessible controls in the active Windows window using UI Automation. Use after a screenshot to find exact targets.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "pilot_click_element",
            "description": "Click a named accessible control by its id from the latest pilot_elements result. Controls with risky labels are blocked.",
            "parameters": {"type": "object", "properties": {"element_id": {"type": "integer"}}, "required": ["element_id"]},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "pilot_move",
            "description": "Move the mouse pointer to a visible coordinate in the latest screenshot without clicking. Requires AI Pilot to be armed.",
            "parameters": {"type": "object", "properties": {"x": {"type": "integer"}, "y": {"type": "integer"}}, "required": ["x", "y"]},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "pilot_click",
            "description": "Click a visible screen coordinate based on the latest screenshot. Coordinates use the screenshot pixel dimensions.",
            "parameters": {"type": "object", "properties": {"x": {"type": "integer"}, "y": {"type": "integer"}}, "required": ["x", "y"]},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "pilot_type",
            "description": "Type ordinary text into the focused non-password field. Never enter credentials or private authentication codes.",
            "parameters": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "pilot_key",
            "description": "Press a safe navigation key only: enter, tab, esc, arrows, pageup or pagedown.",
            "parameters": {"type": "object", "properties": {"key": {"type": "string", "enum": ["enter", "tab", "esc", "up", "down", "left", "right", "pageup", "pagedown"]}}, "required": ["key"]},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "pilot_scroll",
            "description": "Scroll the currently focused desktop window up or down by 1 to 6 notches.",
            "parameters": {"type": "object", "properties": {"direction": {"type": "string", "enum": ["up", "down"]}, "amount": {"type": "integer", "minimum": 1, "maximum": 6}}, "required": ["direction"]},
        },
    },

    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Evaluate a basic arithmetic expression. Use for exact calculations.",
            "parameters": {
                "type": "object",
                "properties": {"expression": {"type": "string"}},
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_local_time",
            "description": "Get the current local time, timezone and UTC time on this computer.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_system_info",
            "description": "Get basic operating system, CPU load and memory usage information.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Search the public web for current information when the user asks for research or up-to-date facts. The query is sent to a public search provider.",
            "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "open_application",
            "description": "Open one of the fixed, allow-listed Windows applications: calculator, notepad, paint, task manager or Windows Settings. Never pass a command or executable path.",
            "parameters": {"type": "object", "properties": {"app_name": {"type": "string", "enum": ["calculator", "notepad", "paint", "task_manager", "settings"]}}, "required": ["app_name"]},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "open_website",
            "description": "Open a public HTTPS website in the default browser when the user explicitly asks to open it. Local and private addresses are blocked.",
            "parameters": {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_documents",
            "description": "Search text from documents the user explicitly uploaded into the local JARVIS library.",
            "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_skills",
            "description": "List the installed read-only JARVIS skills.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "load_skill",
            "description": "Load instructions for an installed skill when a task benefits from a specialised workflow.",
            "parameters": {
                "type": "object",
                "properties": {"skill_id": {"type": "string", "enum": ["aerospace_research", "software_engineering", "content_creation"]}},
                "required": ["skill_id"],
            },
        },
    },
]


def execute_tool(name: str, arguments: Any) -> dict[str, Any]:
    if not isinstance(arguments, dict):
        raise ValueError("Tool arguments must be a JSON object.")
    if name == "pilot_screenshot":
        return desktop_pilot.screenshot()
    if name == "pilot_elements":
        return desktop_pilot.elements()
    if name == "pilot_click_element":
        element_id = arguments.get("element_id")
        if type(element_id) is not int:
            raise ValueError("element_id must be an integer.")
        return desktop_pilot.click_element(element_id)
    if name == "pilot_move":
        x, y = arguments.get("x"), arguments.get("y")
        if type(x) is not int or type(y) is not int:
            raise ValueError("x and y must be integer coordinates.")
        return desktop_pilot.move(x, y)
    if name == "pilot_click":
        x, y = arguments.get("x"), arguments.get("y")
        if type(x) is not int or type(y) is not int:
            raise ValueError("x and y must be integer coordinates.")
        return desktop_pilot.click(x, y)
    if name == "pilot_type":
        value = arguments.get("text")
        if not isinstance(value, str):
            raise ValueError("text must be text.")
        return desktop_pilot.type_text(value)
    if name == "pilot_key":
        value = arguments.get("key")
        if not isinstance(value, str):
            raise ValueError("key must be text.")
        return desktop_pilot.press_key(value)
    if name == "pilot_scroll":
        direction, amount = arguments.get("direction"), arguments.get("amount", 3)
        if not isinstance(direction, str) or type(amount) is not int:
            raise ValueError("direction must be text and amount an integer.")
        return desktop_pilot.scroll(direction, amount)
    if name == "calculator":
        expression = arguments.get("expression")
        if not isinstance(expression, str):
            raise ValueError("expression must be text.")
        return calculate(expression)
    if name == "get_local_time":
        return local_time()
    if name == "get_system_info":
        return system_info()
    if name == "search_web":
        query = arguments.get("query")
        if not isinstance(query, str):
            raise ValueError("query must be text.")
        return search_web(query)
    if name == "open_application":
        app_name = arguments.get("app_name")
        if not isinstance(app_name, str):
            raise ValueError("app_name must be text.")
        return open_application(app_name)
    if name == "open_website":
        url = arguments.get("url")
        if not isinstance(url, str):
            raise ValueError("url must be text.")
        return open_website(url)
    if name == "search_documents":
        query = arguments.get("query")
        if not isinstance(query, str):
            raise ValueError("query must be text.")
        return search_documents(query)
    if name == "list_skills":
        return {"skills": list_skills()}
    if name == "load_skill":
        skill_id = arguments.get("skill_id")
        if not isinstance(skill_id, str):
            raise ValueError("skill_id must be text.")
        return load_skill(skill_id)
    raise ValueError(f"Tool '{name}' is not available.")
