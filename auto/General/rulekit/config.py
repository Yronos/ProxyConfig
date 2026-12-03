"""自动发现独立配方；在内存中组合增删/过滤/转换，不修改用户源配置。"""
import json
from pathlib import Path
from .filter.types import normalize_types
from .sources import safe_path


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as error:
        raise ValueError(f"无法读取配置 {path}: {error}") from error


def validate_types(policy):
    if not isinstance(policy, dict):
        raise ValueError("过滤配置必须是对象")
    normalize_types(policy.get("drop_types", []))
    for field in ("add", "remove", "coverage", "remove_contains", "remove_markers"):
        if field in policy:
            strings(policy[field], field)


def component(path, allowed):
    value = read_json(path)
    if not isinstance(value, dict) or set(value) - allowed - {"description"}:
        raise ValueError(f"{path}: 配置应为对象，允许字段 {sorted(allowed)}")
    return {k: v for k, v in value.items() if k != "description"}


def strings(values, label):
    if not isinstance(values, list) or any(not isinstance(value, str) for value in values):
        raise ValueError(f"{label} 必须是字符串数组")
    return values


def discover(base, directories, pattern):
    """排序确保扫描顺序可复现；显式配置的目录缺失时不能悄悄忽略。"""
    found = set()
    for directory in directories:
        path = safe_path(base, directory)
        if not path.is_dir():
            raise ValueError(f"配置目录不存在: {path}")
        for match in path.rglob(pattern):
            if not match.resolve().is_relative_to(base):
                raise ValueError(f"配置不能通过链接跳出根目录: {match}")
            found.add(match)
    return sorted(found, key=lambda p: p.as_posix())


def load_recipe(path):
    job = read_json(path)
    if not isinstance(job, dict):
        raise ValueError(f"{path}: job.json 必须是对象")
    policy = dict(job.get("filter", {}))
    for name in ("filter", "remove", "add"):
        file = path.with_name(name + ".json")
        if not file.exists():
            continue
        if name == "filter":
            data = read_json(file)
            if not isinstance(data, dict):
                raise ValueError(f"{file}: 过滤配置必须是对象")
            data = {k: v for k, v in data.items() if k != "description"}
            if any(k in data for k in ("add", "remove", "remove_contains", "remove_markers", "drop_types")):
                raise ValueError(f"{file}: 增删规则请分别放入 add.json / remove.json；类型删除使用 remove.json 的 types")
        elif name == "remove":
            raw = component(file, {"rules", "types", "contains", "markers"})
            data = {target: strings(raw[key], f"{file}:{key}") for key, target in
                    [("rules", "remove"), ("types", "drop_types"), ("contains", "remove_contains"), ("markers", "remove_markers")] if key in raw}
        else:
            raw = component(file, {"rules", "overrides_exclude"})
            data = {"add": strings(raw.get("rules", []), str(file))}
            if "overrides_exclude" in raw:
                if not isinstance(raw["overrides_exclude"], bool):
                    raise ValueError(f"{file}: overrides_exclude 必须是布尔值")
                data["add_overrides_exclude"] = raw["overrides_exclude"]
        overlap = set(policy) & set(data)
        if overlap:
            raise ValueError(f"{file}: 重复定义策略字段 {sorted(overlap)}")
        policy.update(data)
    job["filter"] = policy
    conversion = None
    file = path.with_name("convert.json")
    if file.exists():
        conversion = component(file, {"outputs", "filter", "local"})
        conversion.setdefault("local", False)
        conversion["source"] = {"path": job["output"], "format": "cidr" if job.get("kind") == "cidr" else "rules"}
    return job, conversion


def load(path):
    path = Path(path).resolve()
    config = read_json(path)
    if config.get("version") != 2:
        raise ValueError("配置 version 必须是 2")
    if "type_filter_file" in config or "type_filter" in config:
        raise ValueError("不支持全局类型剔除；请在对应配方的 remove.json 中配置 types")
    for field, target in (("compatibility_file", "compatibility"), ("unsupported_file", "allowed_unsupported")):
        if config.get(field):
            config[target] = read_json(safe_path(path.parent, config[field]))
    policies = read_json(safe_path(path.parent, config["policy_file"])) if config.get("policy_file") else {}
    jobs, conversions = [], list(config.get("conversions", []))
    # 旧版 job_files/内联配置继续可读，默认目录已迁移为一配方一目录。
    for filename in config.get("job_files", []):
        jobs.extend(read_json(safe_path(path.parent, filename)))
    jobs.extend(config.get("jobs", []))
    for recipe in discover(path.parent, config.get("recipe_dirs", []), "job.json"):
        job, conversion = load_recipe(recipe)
        jobs.append(job)
        if conversion:
            conversions.append(conversion)
    for file in discover(path.parent, config.get("conversion_dirs", []), "*.json"):
        conversions.append(component(file, {"source", "outputs", "filter", "local"}))
    by_id, outputs = {}, {}
    for job in jobs:
        ident = job["id"]
        policy = job.get("filter", {})
        if "preset" in policy:
            if policy["preset"] not in policies:
                raise ValueError(f"未知过滤预设: {policy['preset']}")
            policy = {**policies[policy["preset"]], **{k: v for k, v in policy.items() if k != "preset"}}
            job["filter"] = policy
        validate_types(policy)
        if ident in by_id:
            raise ValueError(f"任务 ID 重复: {ident}")
        output = Path(job["output"]).as_posix()
        safe_path(path.parent, output)
        if output in outputs:
            raise ValueError(f"多个任务写入同一文件: {output}")
        if not job.get("sources"):
            raise ValueError(f"任务没有输入源: {ident}")
        outputs[output], by_id[ident] = ident, job
        for source in job.get("sources", []) + job.get("references", []):
            validate_source(source)
    config["jobs"], config["producers"], config["conversions"] = by_id, outputs, conversions
    if not isinstance(config.get("workers", 6), int) or not 1 <= config.get("workers", 6) <= 32:
        raise ValueError("workers 必须在 1..32 之间")
    if config.get("unsupported", "report") not in {"report", "error"}:
        raise ValueError("unsupported 必须是 report 或 error")
    if set(config.get("targets", [])) - {"mihomo", "sing-box"}:
        raise ValueError("未知 targets")
    occupied = set()
    for conversion in conversions:
        validate_source(conversion["source"])
        validate_types(conversion.get("filter", {}))
        if "local" in conversion and not isinstance(conversion["local"], bool):
            raise ValueError("convert.local 必须是布尔值")
        if not conversion.get("outputs") or set(conversion["outputs"]) - {"mihomo", "sing-box"}:
            raise ValueError("convert 配置必须指定有效的 outputs")
        for app, output in conversion["outputs"].items():
            safe_path(path.parent, output)
            if (app, output) in occupied:
                raise ValueError(f"转换输出重复: {app}: {output}")
            occupied.add((app, output))
    return config


def validate_source(source):
    if len(set(source) & {"job", "path", "url"}) != 1:
        raise ValueError(f"输入必须指定且仅指定 job/path/url 之一: {source}")
    if source.get("format", "rules") not in {"rules", "domainset", "cidr", "auto"}:
        raise ValueError(f"未知输入格式: {source}")


def producer(source, config):
    return source.get("job") or config["producers"].get(Path(source.get("path", "")).as_posix())


def plan(config, selected=None):
    jobs = config["jobs"]
    selected = selected if selected is not None else [key for key, job in jobs.items() if job.get("enabled", True)]
    ordered, active, done = [], set(), set()

    def visit(ident):
        if ident not in jobs:
            raise ValueError(f"未知任务: {ident}")
        if ident in active:
            raise ValueError(f"任务存在循环依赖: {ident}")
        if ident in done:
            return
        active.add(ident)
        job = jobs[ident]
        for source in job.get("sources", []) + job.get("references", []):
            dependency = producer(source, config)
            if dependency:
                visit(dependency)
        active.remove(ident)
        done.add(ident)
        ordered.append(ident)

    for ident in selected:
        visit(ident)
    return ordered
