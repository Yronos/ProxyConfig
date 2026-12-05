"""构建编排：共享输入 -> 有序过滤 -> 应用转换 -> 编译 -> 发布独立对比目录。"""
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import yaml

from .config import plan, producer
from .convert import load_adapter, render_list
from .convert.compatibility import preserve_provider
from .filter import apply
from .filter.cidr import operate as cidr_operate
from .filter.native import clean_markers
from .model import Rule, parse
from .cache import BuildCache
from .compiler import Compiler
from .fingerprints import digest, implementation, rule_data
from .sources import Sources, atomic_write, safe_path
from .catalog import count_sing_box, render_catalogs


@contextmanager
def output_transaction(destination, repository):
    """失败时保留上一轮产物；只替换带所有权标记的独立目录。"""
    destination, repository = Path(destination).resolve(), Path(repository).resolve()
    # 对比阶段禁止输出覆盖 rules、代码、仓库根目录或其祖先。
    protected = [repository / name for name in ("rules", "auto", ".github", ".git")]
    if repository.is_relative_to(destination) or any(destination == p or destination.is_relative_to(p) for p in protected if p.name != 'auto'):
        raise ValueError(f"对比输出不得覆盖仓库或原始文件: {destination}")
    if destination.is_relative_to(repository / "auto") and not destination.is_relative_to(repository / "auto/General/.build"):
        raise ValueError("auto 下的对比输出仅允许放在 auto/General/.build 内")
    destination.parent.mkdir(parents=True, exist_ok=True)
    lock = destination.with_name(destination.name + ".lock")
    try:
        descriptor = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError as error:
        raise RuntimeError(f"已有构建占用输出目录: {lock}") from error
    os.close(descriptor)
    stage = Path(tempfile.mkdtemp(prefix=destination.name + ".stage-", dir=destination.parent))
    backup = destination.with_name(destination.name + ".previous")
    try:
        if backup.exists():
            raise RuntimeError(f"发现未恢复的旧构建目录，请先检查: {backup}")
        if destination.exists() and not (destination / ".rulekit-output").is_file():
            raise ValueError(f"目录不属于 rulekit，拒绝替换: {destination}")
        yield stage
        (stage / ".rulekit-output").write_text("rulekit-v2\n", encoding="utf-8")
        if destination.exists():
            destination.rename(backup)
        try:
            stage.rename(destination)
        except BaseException:
            if backup.exists():
                backup.rename(destination)
            raise
        if backup.exists():
            shutil.rmtree(backup)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
        lock.unlink(missing_ok=True)


class Builder:
    def __init__(self, config, root, *, offline=False, compile=False, targets=None, binaries=None, rebuild=False):
        self.config, self.root = config, Path(root).resolve()
        self.sources = Sources(self.root, safe_path(self.root, config["cache_dir"]), config.get("network"), offline)
        self.compile = compile
        self.targets = targets if targets is not None else config.get("targets", [])
        self.binaries = binaries or {}
        incremental = config.get("incremental", {})
        self.cache = BuildCache(safe_path(self.root, incremental.get("cache_dir", str(Path(config["cache_dir"]).parent / "artifacts"))),
                                incremental.get("enabled", True) and not rebuild)
        self.code = {stage: implementation(stage) for stage in ("filter", "convert")}
        self.compiler = Compiler(self.binaries, self.cache, self.code["convert"])
        self.incremental = {stage: {"built": 0, "reused": 0} for stage in ("filter", "convert", "compile")}
        self.results, self.parsed, self.written = {}, {}, set()
        self.compile_tasks = []
        self.report = {"version": 2, "jobs": {}, "artifacts": [], "unsupported": {}, "inputs": {}, "compilers": {},
                       "config_sha256": hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()}
        self.report.update(compile_requested=compile, allowed_unsupported={}, unexpected_unsupported={},
                           native_filter={}, filtering={}, aliases={}, snapshots=[], targets=self.targets)
        self.report["incremental"] = self.incremental
        self.adapters = {name: load_adapter(name) for name in self.targets}

    def read(self, source, use_jobs=True):
        ident = producer(source, self.config) if use_jobs else None
        if ident:
            if ident not in self.results:
                raise ValueError(f"依赖尚未构建: {ident}")
            return self.results[ident]
        if not use_jobs and source.get("job"):
            dependency = self.config["jobs"].get(source["job"])
            if not dependency or not dependency.get("output"):
                raise ValueError(f"local 需要依赖任务 {source['job']} 的已有 output；请改用 full")
            source = {"path": dependency["output"], "format": "cidr" if dependency.get("kind") == "cidr" else "rules"}
        location = source.get("path") or source.get("url")
        fmt = source.get("format", "rules")
        key = (location, fmt)
        if key not in self.parsed:
            content = self.sources.read(location)
            self.report["inputs"][location] = hashlib.sha256(content.encode()).hexdigest()
            try:
                rules = parse(content, fmt)
            except ValueError as error:
                raise ValueError(f"{location}: {error}") from error
            if not rules and not source.get("allow_empty", False):
                raise ValueError(f"输入没有有效规则: {location}")
            self.parsed[key] = rules
        return self.parsed[key]

    def write(self, relative, content):
        relative = Path(relative).as_posix()
        if relative in self.written:
            raise ValueError(f"输出文件冲突: {relative}")
        path = safe_path(self.stage, relative)
        atomic_write(path, content)
        self.written.add(relative)
        return path

    def convert(self, rules, outputs, *, filtering=None):
        for app, base in outputs.items():
            if app not in self.targets:
                continue
            self.report['filtering'][base] = filtering if filtering is not None else {'removed': 0}
            adapter = self.adapters[app]
            key = digest({"code": self.code["convert"], "app": app, "rules": rule_data(rules)})
            cached = self.cache.get("convert", key)
            if cached is None:
                artifacts, unsupported = adapter.convert(rules)
                self.cache.put("convert", key, {"artifacts": artifacts, "unsupported": unsupported})
                self.incremental["convert"]["built"] += 1
            else:
                artifacts, unsupported = cached["artifacts"], cached["unsupported"]
                self.incremental["convert"]["reused"] += 1
            if unsupported:
                self.report["unsupported"][base] = unsupported
                allowance = self.config.get('allowed_unsupported', {}).get(base, {})
                expected = allowance.get('rules', [])
                accepted = [rule for rule in unsupported if rule in expected]
                unexpected = [rule for rule in unsupported if rule not in expected]
                if accepted:
                    self.report['allowed_unsupported'][base] = {'rules': accepted, 'reason': allowance['reason']}
                if unexpected:
                    self.report['unexpected_unsupported'][base] = unexpected
                if unexpected and self.config.get("unsupported") == "error":
                    raise ValueError(f"{base}: {len(unexpected)} 条规则无法转换且未经显式允许")
            if app == 'mihomo':
                behavior = self.config.get('compatibility', {}).get('mihomo', {}).get(base)
                artifacts = preserve_provider(artifacts, behavior)
            for artifact in artifacts:
                relative = base + artifact["suffix"]
                path = self.write(relative, artifact["content"])
                info = {k: v for k, v in artifact.items() if k not in {"content", "suffix", "compile"}}
                info.update({"path": relative, "app": app, "base": base, "compiled": False})
                info['compile_required'] = bool(artifact['compile'])
                if info.get('complete_suffix'):
                    info['complete'] = base + info.pop('complete_suffix')
                self.report["artifacts"].append(info)
                if self.compile and artifact["compile"]:
                    self.schedule_compile(app, path, info)

    def schedule_compile(self, app, source, info):
        target = source.with_suffix(".mrs" if app == "mihomo" else ".srs")
        relative = target.relative_to(self.stage).as_posix()
        if relative in self.written:
            raise ValueError(f"编译输出冲突: {relative}")
        self.written.add(relative)
        task = self.compiler.prepare(app, self.adapters[app], source, target, info)
        self.report["compilers"].update(self.compiler.versions)
        if task is not None:
            self.compile_tasks.append(task)

    def run_job(self, job, *, use_jobs=True, write_output=True):
        rules = [r for source in job["sources"] for r in self.read(source, use_jobs=use_jobs)]
        references = [r for source in job.get("references", []) for r in self.read(source, use_jobs=use_jobs)]
        key = digest({"code": self.code["filter"], "rules": rule_data(rules, original=True), "references": rule_data(references, original=True),
                      "policy": job.get("filter", {}), "kind": job.get("kind", "rules"), "operation": job.get("operation")})
        cached = self.cache.get("filter", key)
        if cached is not None:
            output = [Rule(kind, value, tuple(options), original) for kind, value, options, original in cached["rules"]]
            stats = cached["stats"]
            self.incremental["filter"]["reused"] += 1
        elif job.get("kind") == "cidr":
            if not any(r.kind in {"IP-CIDR", "IP-CIDR6"} for r in rules) or not any(r.kind in {"IP-CIDR", "IP-CIDR6"} for r in references):
                raise ValueError(f"{job['id']}: IP 输入或参照集为空")
            output = cidr_operate(rules, references, job["operation"])
            stats = {"input": len(rules), "output": len(output), "operation": job["operation"],
                     "ignored_non_ip": [r.render() for r in rules if r.kind not in {"IP-CIDR", "IP-CIDR6"}]}
            output, filtered_stats = apply(output, job.get("filter", {}))
            stats["post_filter"] = filtered_stats
        else:
            output, stats = apply(rules, job.get("filter", {}), references)
        if cached is None:
            self.cache.put("filter", key, {"rules": rule_data(output, original=True), "stats": stats})
            self.incremental["filter"]["built"] += 1
        stats["output"] = len(output)
        stats["types"] = dict(sorted(Counter(r.kind for r in output).items()))
        self.results[job["id"]] = output
        self.report["jobs"][job["id"]] = stats
        if not job.get("output") or not write_output:
            pass
        elif job.get("kind") == "cidr":
            if job.get("split_ipv6", True):
                for version, suffix in [("IP-CIDR", ".txt"), ("IP-CIDR6", "_ipv6.txt")]:
                    path = str(Path(job["output"]).with_suffix("")) + suffix
                    self.write(path, "\n".join(r.value for r in output if r.kind == version) + "\n")
            else:
                self.write(job["output"], "\n".join(r.value for r in output) + "\n")
        else:
            provenance = "".join("# Source: " + (s.get("url") or s.get("path") or "job:" + s["job"]) + "\n" for s in job["sources"])
            self.write(job["output"], provenance + render_list(output, preserve_source=job.get("filter", {}).get("preserve_source", False)))
        print(f"[filter] {job['id']}: {len(rules)} -> {len(output)}")

    def native(self, source, relative, app, behavior=None, markers=()):
        content = source.read_text(encoding="utf-8-sig")
        self.report["inputs"]["native:" + relative] = hashlib.sha256(content.encode()).hexdigest()
        self.report['native_filter'][relative] = {'removed': 0}
        if app == "sing-box":
            data = json.loads(content)
            if not isinstance(data.get("version"), int) or not isinstance(data.get("rules"), list):
                raise ValueError(f"无效的原生 sing-box 规则集: {source}")
            if markers:
                before = count_sing_box(data)
                data, removed = clean_markers(data, markers)
                self.report['native_filter'][relative] = {'markers_removed': len(removed),
                                                         'removed': before - count_sing_box(data)}
                content = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
            rule_count = count_sing_box(data)
        else:
            data = yaml.safe_load(content)
            if not isinstance(data, dict) or not isinstance(data.get('payload'), list):
                raise ValueError(f"无效的原生 mihomo 规则集: {source}")
            rule_count = len(data['payload'])
        path = self.write(relative, content)
        info = {"path": relative, "app": app, "native": True, "compiled": False,
                "base": str(Path(relative).with_suffix('')).replace('\\', '/'), "rule_count": rule_count}
        if behavior:
            info["behavior"] = behavior
        # sing-box 支持真实的空 rules 数组，编译后保持旧 SRS 地址且不会匹配任何流量。
        info['compile_required'] = True if app == 'sing-box' else behavior in {'domain', 'ipcidr'}
        self.report["artifacts"].append(info)
        if self.compile and info['compile_required']:
            self.schedule_compile(app, path, info)

    def build(self, stage, *, profile="full", selected=None, upstream=None):
        started = time.perf_counter()
        self.stage = Path(stage)
        def revision(path):
            try:
                top = subprocess.run(['git', '-C', str(path), 'rev-parse', '--show-toplevel'],
                                     capture_output=True, text=True, check=True).stdout.strip()
                if Path(top).resolve() != Path(path).resolve():
                    return None
                return subprocess.run(['git', '-C', str(path), 'rev-parse', 'HEAD'],
                                      capture_output=True, text=True, check=True).stdout.strip()
            except (OSError, subprocess.SubprocessError):
                return None
        self.report['provenance'] = {'source_commit': revision(self.root),
                                     'upstream_commit': revision(upstream) if upstream else None,
                                     'github_run_id': os.environ.get('GITHUB_RUN_ID'),
                                     'github_run_attempt': os.environ.get('GITHUB_RUN_ATTEMPT')}
        self.report['complete'] = profile == 'full' and selected is None and bool(upstream)
        order = plan(self.config, selected) if profile == "full" else []
        self.report["profile"], self.report["order"] = profile, order
        locations = []
        for ident in order:
            job = self.config["jobs"][ident]
            for source in job["sources"] + job.get("references", []):
                if not producer(source, self.config):
                    locations.append(source.get("url") or source["path"])
        self.sources.prefetch(locations, self.config.get("workers", 6))
        for ident in order:
            self.run_job(self.config["jobs"][ident])

        converted = set()
        # 显式映射承接旧输出名称；路径依赖在 full 模式使用本轮结果。
        for conversion in self.config.get("conversions", []):
            source = conversion["source"]
            ident = producer(source, self.config)
            if profile == "local" and not conversion.get("local", True):
                continue
            if selected is not None and ident not in order:
                continue
            if profile == "full" and ident and ident not in order:
                continue
            if profile == "local" and ident and not self.config["jobs"][ident].get("enabled", True):
                continue
            if profile == "local" and ident and not conversion.get("local_source") and not self.config["jobs"][ident].get("output"):
                if ident not in self.results:
                    self.run_job(self.config["jobs"][ident], use_jobs=False, write_output=False)
                rules = self.results[ident]
            else:
                local_source = conversion.get("local_source", source) if profile == "local" else source
                rules = self.read(local_source, use_jobs=profile == "full")
            # 只累计此任务与紧接着的转换过滤；不重复追溯依赖任务已完成的筛选。
            removed = self.report['jobs'].get(ident, {}).get('removed') if ident else 0
            if profile == 'local' and conversion.get('local_source'):
                removed = None
            filtering = {'removed': removed}
            if ident:
                filtering['job'] = ident
            if conversion.get("filter"):
                rules, stats = apply(rules, conversion["filter"])
                filtering['post_filter'] = stats
                if removed is not None:
                    filtering['removed'] += stats['removed']
            self.convert(rules, conversion["outputs"], filtering=filtering)
            for app in conversion["outputs"]:
                source_output = self.config["jobs"][ident].get("output") if ident else source.get("path")
                converted.add((source_output, app))
        if profile == "full":
            for ident in order:
                job = self.config["jobs"][ident]
                for app in job.get("targets", self.targets):
                    if (job["output"], app) in converted:
                        continue
                    relative = Path(job["output"]).relative_to("rules").with_suffix("").as_posix()
                    self.convert(self.results[ident], {app: f"rules/{app}/{relative}"},
                                 filtering={'job': ident, 'removed': self.report['jobs'][ident].get('removed')})
        if selected is None:
            for entry in self.config.get("manual", []):
                if entry["app"] in self.targets:
                    for path in sorted(self.root.glob(entry["glob"])):
                        self.native(path, path.relative_to(self.root).as_posix(), entry["app"], entry.get("behavior"))
        if upstream:
            self.import_upstream(Path(upstream))
        if profile == 'full' and selected is None:
            for entry in self.config.get('snapshots', []):
                location = entry['source']
                content = self.sources.read(location)
                self.report['inputs'][location] = hashlib.sha256(content.encode()).hexdigest()
                self.write(entry['output'], content)
                self.report['snapshots'].append(entry['output'])
        with ThreadPoolExecutor(max_workers=min(self.config.get("workers", 6), 4)) as pool:
            list(pool.map(self.compiler.compile, self.compile_tasks))
        self.incremental["compile"].update(built=len(self.compile_tasks), reused=self.compiler.reused)
        self.report["compiler_sha256"] = {app: identity[1] for app, identity in self.compiler.identities.items()}
        if selected is None:
            for destination, source in self.config.get('compatibility', {}).get('aliases', {}).items():
                if source not in self.written:
                    # local/不编译模式没有相应产物时不制造过期副本。
                    if profile != 'full' or (not self.compile and Path(source).suffix in {'.mrs', '.srs'}):
                        continue
                    raise ValueError(f'兼容别名的源未生成: {source}')
                self.write(destination, safe_path(self.stage, source).read_bytes())
                self.report['aliases'][destination] = source
                original = next((x for x in self.report['artifacts'] if x['path'] == source), None)
                if original:
                    info = {**original, 'path': destination, 'alias_of': source,
                            'base': str(Path(destination).with_suffix('')).replace('\\', '/')}
                    if info.get('binary'):
                        info['binary'] = str(Path(destination).with_suffix(Path(info['binary']).suffix)).replace('\\', '/')
                    self.report['artifacts'].append(info)
        catalogs, self.report['catalogs'] = render_catalogs(self.report, self.config, self.written)
        for name, content in catalogs.items():
            self.write(name, content)
        self.report["files"] = {name: hashlib.sha256(safe_path(stage, name).read_bytes()).hexdigest() for name in sorted(self.written)}
        self.report["elapsed_seconds"] = round(time.perf_counter() - started, 3)
        self.write("build-report.json", json.dumps(self.report, ensure_ascii=False, indent=2) + "\n")
        self.write("mihomo-providers.json", json.dumps({x["path"]: {
            "behavior": x["behavior"], "mrs_subset": x.get("subset", False), "binary": x.get("binary"),
            **{key: x[key] for key in ('complete', 'compatibility', 'previous_behavior', 'alias_of') if key in x}
        } for x in self.report["artifacts"] if x["app"] == "mihomo"}, ensure_ascii=False, indent=2) + "\n")
        return self.report

    @staticmethod
    def compile_one(task):
        # 保留既有调用入口；新构建由 Compiler 管理编译和缓存。
        Compiler.run(task)

    def import_upstream(self, root):
        """上游只检出一次；应用分别读取原生目录，保留原生 JSON 的逻辑结构。"""
        for app in self.targets:
            entry = self.config["upstream"][app]
            directory = safe_path(root, entry["directory"])
            files = sorted(directory.glob(entry["pattern"]))
            if not files:
                raise ValueError(f"上游目录为空或布局已变化，请更新配置: {directory}")
            for path in files:
                relative = path.relative_to(directory)
                if app == "sing-box":
                    self.native(path, f"rules/{app}/sukka/{relative.as_posix()}", app,
                                markers=entry.get('remove_markers', []))
                else:
                    content = path.read_text(encoding="utf-8-sig")
                    self.report["inputs"]["upstream:mihomo/" + relative.as_posix()] = hashlib.sha256(content.encode()).hexdigest()
                    if entry.get('copy_original', False):
                        snapshot = f'rules/{app}/sukka/{relative.as_posix()}'
                        self.write(snapshot, content)
                        self.report['snapshots'].append(snapshot)
                    rules = parse(content, "auto")
                    rules, stats = apply(rules, entry.get("filter", {}))
                    self.convert(rules, {app: f"rules/{app}/sukka/{relative.with_suffix('').as_posix()}"},
                                 filtering={'removed': stats['removed'], 'filter': stats})
