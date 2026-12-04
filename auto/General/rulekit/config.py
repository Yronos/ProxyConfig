"""自动发现统一任务；在内存中归一化配置，兼容读取历史 JSON 配方。"""
import json
import re
from pathlib import Path
from .filter.types import normalize_types
from .sources import safe_path
from .schema import fields


# 历史 API 名保留；实际按扩展名读取 YAML 或 JSON。
from .config_io import read_config, default_pipeline
read_json = read_config


def validate_types(policy):
    fields(policy, "filter")
    normalize_types(policy.get("drop_types", []))
    for field in ("add", "remove", "coverage", "remove_coverage", "remove_contains", "remove_markers", "suffixes", "suffix_to_domain",
                  "regional_tlds", "second_level_indicators", "special_purpose_cctlds", "generic_tlds"):
        if field in policy:
            strings(policy[field], field)
    if policy.get("mode", "exact") not in {"exact", "covered", "uncovered", "suffix_allow", "suffix_deny", "regional"}:
        raise ValueError(f"未知过滤模式: {policy['mode']}")
    if policy.get("threshold", 5) < 1:
        raise ValueError("threshold 必须至少为 1")
    if policy.get("exact_match", "value") not in {"value", "line"}:
        raise ValueError("exact_match 必须是 value 或 line")
    if policy.get("coverage_scope", "domains") not in {"domains", "all"}:
        raise ValueError("coverage_scope 必须是 domains 或 all")
    if policy.get("mode") == "regional":
        for name in ("regional_tlds", "second_level_indicators", "special_purpose_cctlds", "generic_tlds"):
            if name not in policy:
                raise ValueError(f"regional 缺少 {name}")
    for entry in policy.get("remove_keys", []):
        if not isinstance(entry, list) or len(entry) != 2 or any(not isinstance(x, str) for x in entry):
            raise ValueError("remove_keys 必须是 [类型, 值] 二元字符串数组")


def expand_policy(policy, policies):
    """所有配置入口使用相同预设展开；说明不参与有效计算策略。"""
    fields(policy, "filter")
    policy = {key: value for key, value in policy.items() if key != "description"}
    if "preset" in policy:
        name = policy.pop("preset")
        if name not in policies or not isinstance(policies[name], dict):
            raise ValueError(f"未知过滤预设: {name}")
        if "preset" in policies[name]:
            raise ValueError(f"预设 {name} 不能再次引用 preset")
        policy = {**{key: value for key, value in policies[name].items() if key != "description"}, **policy}
    validate_types(policy)
    return policy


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
    fields(job, "job", str(path))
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
            if any(k in data for k in ("add", "remove", "remove_coverage", "remove_contains", "remove_markers", "drop_types")):
                raise ValueError(f"{file}: 增删规则请分别放入 add.json / remove.json；类型删除使用 remove.json 的 types")
        elif name == "remove":
            raw = component(file, {"rules", "types", "contains", "markers", "coverage"})
            data = {target: strings(raw[key], f"{file}:{key}") for key, target in
                    [("rules", "remove"), ("types", "drop_types"), ("contains", "remove_contains"), ("markers", "remove_markers"),
                     ("coverage", "remove_coverage")] if key in raw}
            fields(raw, "remove", str(file))
        else:
            raw = component(file, {"rules", "overrides_exclude"})
            fields(raw, "add", str(file))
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
    if isinstance(config, dict) and ("type_filter_file" in config or "type_filter" in config):
        raise ValueError("不支持全局类型剔除；请在对应配方的 remove.json 中配置 types")
    fields(config, "pipeline", str(path))
    if config.get("version") not in {2, 3}:
        raise ValueError("配置 version 必须是 2 或 3")
    for name in ("task_dirs", "recipe_dirs", "conversion_dirs", "job_files", "targets"):
        strings(config.get(name, []), name)
    network = fields(config.get("network", {}), "network")
    for name in ("timeout", "retries", "max_bytes"):
        if name in network and network[name] <= 0:
            raise ValueError(f"network.{name} 必须大于 0")
    if network.get("cache_ttl_seconds", 0) < 0:
        raise ValueError("network.cache_ttl_seconds 不能小于 0")
    fields(config.get("incremental", {}), "incremental")
    for field, target in (("compatibility_file", "compatibility"), ("unsupported_file", "allowed_unsupported")):
        if config.get(field):
            config[target] = read_json(safe_path(path.parent, config[field]))
    policies = read_json(safe_path(path.parent, config["policy_file"])) if config.get("policy_file") else {}
    if not isinstance(policies, dict):
        raise ValueError("policy_file 必须是预设名到策略的对象映射")
    for name, policy in policies.items():
        if name != "description":
            fields(policy, "filter", f"policies.{name}")
    jobs, conversions = [], list(config.get("conversions", []))
    # 旧 JSON 继续可读；默认使用 task_dirs 中的一任务一份 YAML。
    for filename in config.get("job_files", []):
        entries = read_json(safe_path(path.parent, filename))
        if not isinstance(entries, list):
            raise ValueError(f"{filename}: 必须是 job 对象数组")
        jobs.extend(entries)
    jobs.extend(config.get("jobs", []))
    for recipe in discover(path.parent, config.get("recipe_dirs", []), "job.json"):
        job, conversion = load_recipe(recipe)
        jobs.append(job)
        if conversion:
            conversions.append(conversion)
    for file in discover(path.parent, config.get("conversion_dirs", []), "*.json"):
        conversions.append(component(file, {"source", "outputs", "filter", "local"}))
    from .tasks import load_tasks
    task_jobs, task_conversions = load_tasks(config, path.parent)
    jobs.extend(task_jobs)
    conversions.extend(task_conversions)
    by_id, outputs = {}, {}
    for job in jobs:
        fields(job, "job")
        ident = job["id"]
        if "filter" in job:
            job["filter"] = expand_policy(job["filter"], policies)
        if job.get("kind", "rules") not in {"rules", "cidr"}:
            raise ValueError(f"{ident}: 未知 kind")
        if job.get("kind") == "cidr" and job.get("operation") not in {"difference", "intersection"}:
            raise ValueError(f"{ident}: CIDR operation 必须是 difference 或 intersection")
        if set(strings(job.get("targets", []), "job.targets")) - {"mihomo", "sing-box"}:
            raise ValueError(f"{ident}: 未知 targets")
        if ident in by_id:
            raise ValueError(f"任务 ID 重复: {ident}")
        if job.get("output"):
            output = Path(job["output"]).as_posix()
            safe_path(path.parent, output)
            if output in outputs:
                raise ValueError(f"多个任务写入同一文件: {output}")
            outputs[output] = ident
        elif job.get("targets", config.get("targets", [])):
            raise ValueError(f"{ident}: 无 output 时不能自动推导 targets；请使用 convert.outputs")
        if not job.get("sources"):
            raise ValueError(f"任务没有输入源: {ident}")
        by_id[ident] = job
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
        fields(conversion, "conversion")
        if "source" not in conversion:
            raise ValueError("独立转换缺少 source")
        validate_source(conversion["source"])
        if "local_source" in conversion:
            validate_source(conversion["local_source"])
        if "filter" in conversion:
            conversion["filter"] = expand_policy(conversion["filter"], policies)
        if "local" in conversion and not isinstance(conversion["local"], bool):
            raise ValueError("convert.local 必须是布尔值")
        if not conversion.get("outputs") or set(conversion["outputs"]) - {"mihomo", "sing-box"}:
            raise ValueError("convert 配置必须指定有效的 outputs")
        for app, output in conversion["outputs"].items():
            if not isinstance(output, str) or not output:
                raise ValueError(f"outputs.{app}: 必须是非空路径")
            safe_path(path.parent, output)
            if (app, output) in occupied:
                raise ValueError(f"转换输出重复: {app}: {output}")
            occupied.add((app, output))
    for entry in config.get("manual", []):
        fields(entry, "manual")
        safe_path(path.parent, entry["glob"])
        if entry["app"] not in {"mihomo", "sing-box"} or entry.get("behavior", "domain") not in {"domain", "ipcidr", "classical"}:
            raise ValueError("manual: 无效的 app 或 behavior")
    for app, entry in config.get("upstream", {}).items():
        fields(entry, "upstream", f"upstream.{app}")
        if app not in {"mihomo", "sing-box"}:
            raise ValueError(f"未知上游客户端 {app}")
        safe_path(path.parent, entry["directory"])
        safe_path(path.parent, entry["pattern"])
        if "filter" in entry:
            entry["filter"] = expand_policy(entry["filter"], policies)
        strings(entry.get("remove_markers", []), "upstream.remove_markers")
    for entry in config.get("snapshots", []):
        fields(entry, "snapshot")
        safe_path(path.parent, entry["output"])
    compatibility = fields(config.get("compatibility", {}), "compatibility")
    for name, behavior in compatibility.get("mihomo", {}).items():
        safe_path(path.parent, name)
        if behavior not in {"domain", "ipcidr", "classical"}:
            raise ValueError(f"未知兼容 behavior: {behavior}")
    for name, source in compatibility.get("aliases", {}).items():
        safe_path(path.parent, name)
        safe_path(path.parent, source)
    for name, entry in compatibility.get("retired", {}).items():
        safe_path(path.parent, name)
        fields(entry, "retired")
        if not re.fullmatch(r"[0-9a-f]{64}", entry["sha256"]):
            raise ValueError(f"{name}: 无效 sha256")
    for name, entry in config.get("allowed_unsupported", {}).items():
        if name == "description":
            continue
        safe_path(path.parent, name)
        fields(entry, "unsupported_entry")
        strings(entry["rules"], "unsupported.rules")
    return config


def validate_source(source):
    fields(source, "source")
    if len(set(source) & {"job", "path", "url"}) != 1:
        raise ValueError(f"输入必须指定且仅指定 job/path/url 之一: {source}")
    if source.get("format", "rules") not in {"rules", "domainset", "cidr", "auto"}:
        raise ValueError(f"未知输入格式: {source}")
    if "url" in source and not source["url"].startswith(("http://", "https://")):
        raise ValueError("source.url 必须使用 HTTP 或 HTTPS")
    if "path" in source:
        safe_path(Path.cwd(), source["path"])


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
