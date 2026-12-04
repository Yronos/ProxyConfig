#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从混合格式的规则文件中筛选出未被 rule-set 格式规则覆盖的规则
支持前者文件同时包含 domainset 和 rule-set 格式
输出为 rule-set 格式（.list）
"""

# ============================================================
# 📝 配置区域 - 在这里填入你的文件链接
# ============================================================

# 前者文件 (支持 domainset 和 rule-set 混合格式) - 填入一个 URL 或本地路径
DOMAINSET_URL = "https://raw.githubusercontent.com/TG-Twilight/AWAvenue-Ads-Rule/main/Filters/AWAvenue-Ads-Rule-Surge-RULE-SET.list"

# 后者文件列表 (rule-set 格式) - 可以填入多个 URL 或本地路径
RULESET_URLS = [
    "https://raw.githubusercontent.com/Yronos/ProxyConfig/refs/heads/main/rules/iOSreject.list",
]

# 自定义规则 - 手动添加没有规则集的服务
# 格式：每行一条规则，支持三种类型
CUSTOM_RULES = """

"""

# 输出文件名 (留空则自动生成)
OUTPUT_FILE = "RejectSupplements.list"

# 是否显示详细匹配信息
VERBOSE = False

# ============================================================
# 以下是脚本代码，无需修改
# ============================================================

import os
import sys
import time
from typing import Dict, List, Optional, Set, Tuple
from urllib.parse import urlparse

import requests


class SuffixTrie:
    """反向字典树，用于高效的后缀匹配"""

    def __init__(self):
        self.root: Dict[str, any] = {}

    def add(self, domain: str):
        """添加后缀规则（反向存储）"""
        parts = domain.lower().split(".")[::-1]
        node = self.root

        for part in parts:
            if part not in node:
                node[part] = {}
            node = node[part]

        node["$"] = True

    def match(self, domain: str) -> bool:
        """检查域名是否被任一后缀规则覆盖"""
        parts = domain.lower().split(".")[::-1]
        node = self.root

        for part in parts:
            if part not in node:
                return False
            node = node[part]
            if "$" in node:
                return True

        return False


def convert_github_url(url: str) -> str:
    """将 GitHub 页面 URL 转换为 raw URL"""
    if "github.com" in url and "/blob/" in url:
        url = url.replace("github.com", "raw.githubusercontent.com")
        url = url.replace("/blob/", "/")
    return url


def download_file(url: str, timeout: int = 30) -> Optional[str]:
    """下载文件内容"""
    url = convert_github_url(url)
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f"[错误] 下载失败 {url}: {e}")
        return None


def read_local_file(filepath: str) -> Optional[str]:
    """读取本地文件"""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    except IOError as e:
        print(f"[错误] 读取文件失败 {filepath}: {e}")
        return None


def get_content(path: str) -> Optional[str]:
    """获取内容，支持 URL 和本地文件"""
    if path.startswith("http://") or path.startswith("https://"):
        return download_file(path)
    else:
        return read_local_file(path)


def parse_mixed_format(content: str) -> Tuple[List[Tuple[str, str]], Dict[str, int]]:
    """
    解析混合格式的规则文件（支持 domainset 和 rule-set 格式）

    返回:
        - 规则列表: [(规则值, 规则类型), ...]
        - 格式统计: {"domainset": count, "rule-set": count}
    """
    rules = []
    format_stats = {"domainset": 0, "rule-set": 0, "unknown": 0}

    for line in content.strip().split("\n"):
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("//"):
            continue

        # 尝试解析 rule-set 格式 (DOMAIN,xxx 或 DOMAIN-SUFFIX,xxx 等)
        if "," in line:
            parts = line.split(",", 1)  # 只分割第一个逗号
            if len(parts) >= 2:
                rule_type = parts[0].strip().upper()
                value = parts[1].strip().lower()

                # 只处理域名相关规则
                if rule_type in ["DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD"]:
                    rules.append((value, rule_type))
                    format_stats["rule-set"] += 1
                    continue

        # 解析 domainset 格式
        if line.startswith("."):
            # .domain 格式 -> DOMAIN-SUFFIX
            rules.append((line[1:].lower(), "DOMAIN-SUFFIX"))
            format_stats["domainset"] += 1
        elif line:
            # domain 格式 -> DOMAIN
            rules.append((line.lower(), "DOMAIN"))
            format_stats["domainset"] += 1
        else:
            format_stats["unknown"] += 1

    return rules, format_stats


def parse_custom_rules(custom_rules_text: str) -> Tuple[Set[str], Set[str], Set[str]]:
    """
    解析自定义规则
    返回: (DOMAIN集合, DOMAIN-SUFFIX集合, DOMAIN-KEYWORD集合)
    """
    domains = set()
    domain_suffixes = set()
    domain_keywords = set()

    for line in custom_rules_text.strip().split("\n"):
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("//"):
            continue

        parts = line.split(",")
        if len(parts) < 2:
            continue

        rule_type = parts[0].strip().upper()
        value = parts[1].strip().lower()

        if rule_type == "DOMAIN":
            domains.add(value)
        elif rule_type == "DOMAIN-SUFFIX":
            domain_suffixes.add(value)
        elif rule_type == "DOMAIN-KEYWORD":
            domain_keywords.add(value)

    return domains, domain_suffixes, domain_keywords


def parse_ruleset(content: str) -> Tuple[Set[str], Set[str], Set[str]]:
    """
    解析 rule-set 格式的规则
    返回: (DOMAIN集合, DOMAIN-SUFFIX集合, DOMAIN-KEYWORD集合)
    """
    domains = set()
    domain_suffixes = set()
    domain_keywords = set()

    for line in content.strip().split("\n"):
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("//"):
            continue

        parts = line.split(",")
        if len(parts) < 2:
            continue

        rule_type = parts[0].strip().upper()
        value = parts[1].strip().lower()

        if rule_type == "DOMAIN":
            domains.add(value)
        elif rule_type == "DOMAIN-SUFFIX":
            domain_suffixes.add(value)
        elif rule_type == "DOMAIN-KEYWORD":
            domain_keywords.add(value)

    return domains, domain_suffixes, domain_keywords


def build_suffix_matcher(domain_suffixes: Set[str]) -> SuffixTrie:
    """构建后缀匹配器"""
    trie = SuffixTrie()
    for suffix in domain_suffixes:
        trie.add(suffix)
    return trie


def check_keyword_match(domain: str, keywords: Set[str]) -> bool:
    """检查域名是否包含任一关键词"""
    domain_lower = domain.lower()
    for keyword in keywords:
        if keyword in domain_lower:
            return True
    return False


def check_coverage_batch(
    source_rules: List[Tuple[str, str]],
    domains: Set[str],
    suffix_matcher: SuffixTrie,
    keywords: Set[str],
) -> List[Tuple[str, str]]:
    """
    批量检查规则覆盖情况，返回未被覆盖的规则

    参数:
        source_rules: 源规则列表 [(规则值, 规则类型), ...]
        domains: DOMAIN 规则集合
        suffix_matcher: DOMAIN-SUFFIX 匹配器
        keywords: DOMAIN-KEYWORD 规则集合

    返回: 未被覆盖的规则列表 [(规则值, 规则类型), ...]
    """
    not_covered = []

    for rule_value, rule_type in source_rules:
        is_covered = False

        if rule_type == "DOMAIN":
            # DOMAIN 规则的覆盖检查
            is_covered = (
                rule_value in domains
                or suffix_matcher.match(rule_value)
                or check_keyword_match(rule_value, keywords)
            )
        elif rule_type == "DOMAIN-SUFFIX":
            # DOMAIN-SUFFIX 规则的覆盖检查
            is_covered = suffix_matcher.match(rule_value) or check_keyword_match(
                rule_value, keywords
            )
        elif rule_type == "DOMAIN-KEYWORD":
            # DOMAIN-KEYWORD 规则的覆盖检查
            is_covered = rule_value in keywords

        if not is_covered:
            not_covered.append((rule_value, rule_type))

    return not_covered


def get_filename_from_path(path: str) -> str:
    """从路径或 URL 中提取文件名（不含扩展名）"""
    if path.startswith("http://") or path.startswith("https://"):
        path = urlparse(path).path
    filename = os.path.basename(path)
    name, _ = os.path.splitext(filename)
    return name


def generate_output_filename(ruleset_names: List[str], domainset_name: str) -> str:
    """生成输出文件名"""
    if not ruleset_names:
        ruleset_names = ["unknown"]
    return "-".join(ruleset_names) + "-" + domainset_name + "-uncovered.list"


def ensure_output_dir():
    """确保输出目录存在"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(os.path.dirname(script_dir), "rules")

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"[信息] 创建输出目录: {output_dir}")

    return output_dir


def main():
    print("=" * 60)
    print("规则差异提取脚本（支持混合格式）")
    print("=" * 60)

    start_time = time.time()

    # 获取并解析前者文件（混合格式）
    print(f"\n[1] 获取前者文件 (支持 domainset 和 rule-set 混合格式):")
    print(f"    {DOMAINSET_URL}")
    source_content = get_content(DOMAINSET_URL)
    if source_content is None:
        print("[错误] 无法获取前者文件，退出")
        sys.exit(1)

    source_rules, format_stats = parse_mixed_format(source_content)
    total_rules = len(source_rules)

    print(f"    解析到 {total_rules} 条规则")
    print(f"      - domainset 格式: {format_stats['domainset']} 条")
    print(f"      - rule-set 格式: {format_stats['rule-set']} 条")
    if format_stats["unknown"] > 0:
        print(f"      - 未识别格式: {format_stats['unknown']} 条")

    # 统计规则类型
    rule_type_stats = {}
    for _, rule_type in source_rules:
        rule_type_stats[rule_type] = rule_type_stats.get(rule_type, 0) + 1

    print(f"    规则类型分布:")
    for rule_type, count in sorted(rule_type_stats.items()):
        print(f"      - {rule_type}: {count} 条")

    if total_rules == 0:
        print("[错误] 前者文件中没有有效规则，退出")
        sys.exit(1)

    # 解析自定义规则
    print(f"\n[2] 解析自定义规则:")
    custom_domains, custom_suffixes, custom_keywords = parse_custom_rules(CUSTOM_RULES)
    custom_total = len(custom_domains) + len(custom_suffixes) + len(custom_keywords)
    print(f"    解析到 {custom_total} 条自定义规则")
    print(f"      - DOMAIN: {len(custom_domains)} 条")
    print(f"      - DOMAIN-SUFFIX: {len(custom_suffixes)} 条")
    print(f"      - DOMAIN-KEYWORD: {len(custom_keywords)} 条")

    # 获取并解析后者文件（rule-set）
    print(f"\n[3] 获取后者文件 (rule-set):")
    all_domains: Set[str] = set(custom_domains)
    all_domain_suffixes: Set[str] = set(custom_suffixes)
    all_domain_keywords: Set[str] = set(custom_keywords)
    ruleset_names: List[str] = []

    for ruleset_path in RULESET_URLS:
        print(f"    - {ruleset_path}")
        content = get_content(ruleset_path)
        if content is None:
            print(f"      [警告] 跳过此文件")
            continue

        domains, domain_suffixes, domain_keywords = parse_ruleset(content)
        all_domains.update(domains)
        all_domain_suffixes.update(domain_suffixes)
        all_domain_keywords.update(domain_keywords)
        ruleset_names.append(get_filename_from_path(ruleset_path))
        print(
            f"      DOMAIN: {len(domains)}, DOMAIN-SUFFIX: {len(domain_suffixes)}, DOMAIN-KEYWORD: {len(domain_keywords)}"
        )

    if not all_domains and not all_domain_suffixes and not all_domain_keywords:
        print("[错误] 后者文件中没有有效规则，退出")
        sys.exit(1)

    print(f"\n[4] 后者规则汇总:")
    print(f"    DOMAIN 规则总数: {len(all_domains)} (含自定义 {len(custom_domains)})")
    print(
        f"    DOMAIN-SUFFIX 规则总数: {len(all_domain_suffixes)} (含自定义 {len(custom_suffixes)})"
    )
    print(
        f"    DOMAIN-KEYWORD 规则总数: {len(all_domain_keywords)} (含自定义 {len(custom_keywords)})"
    )

    # 构建后缀匹配器
    print(f"\n[5] 构建后缀匹配器...")
    suffix_matcher = build_suffix_matcher(all_domain_suffixes)
    print(f"    完成")

    # 批量检查覆盖情况
    print(f"\n[6] 开始批量筛选...")
    not_covered = check_coverage_batch(
        source_rules, all_domains, suffix_matcher, all_domain_keywords
    )

    total_not_covered = len(not_covered)
    coverage_rate = (
        (total_rules - total_not_covered) / total_rules * 100 if total_rules > 0 else 0
    )

    print(f"    筛选完成: {total_not_covered}/{total_rules} 条规则未被覆盖")

    # 统计未覆盖规则的类型分布
    not_covered_stats = {}
    for _, rule_type in not_covered:
        not_covered_stats[rule_type] = not_covered_stats.get(rule_type, 0) + 1

    print(f"    未覆盖规则类型分布:")
    for rule_type, count in sorted(not_covered_stats.items()):
        print(f"      - {rule_type}: {count} 条")

    print(f"    覆盖率: {coverage_rate:.2f}%")

    # 确保输出目录存在
    output_dir = ensure_output_dir()

    # 生成输出文件路径
    if OUTPUT_FILE:
        output_filename = OUTPUT_FILE
    else:
        domainset_name = get_filename_from_path(DOMAINSET_URL)
        output_filename = generate_output_filename(ruleset_names, domainset_name)

    output_path = os.path.join(output_dir, output_filename)

    # 写入输出文件（rule-set 格式）
    print(f"\n[7] 写入输出文件: {output_path}")
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(f"# 规则差异提取结果（未被覆盖的规则）\n")
            f.write(f"# 前者文件: {DOMAINSET_URL}\n")
            f.write(f"# 后者文件: {', '.join(RULESET_URLS)}\n")
            f.write(f"# 自定义规则数: {custom_total}\n")
            f.write(f"# 前者规则总数: {total_rules}\n")
            f.write(f"#   - domainset 格式: {format_stats['domainset']} 条\n")
            f.write(f"#   - rule-set 格式: {format_stats['rule-set']} 条\n")
            f.write(f"# 未被覆盖规则数: {total_not_covered}\n")
            f.write(f"# 覆盖率: {coverage_rate:.2f}%\n")
            f.write(f"#\n")

            # 写入所有未覆盖的规则
            for rule_value, rule_type in not_covered:
                f.write(f"{rule_type},{rule_value}\n")

        print(f"    成功写入 {total_not_covered} 条未被覆盖的规则")
    except IOError as e:
        print(f"[错误] 写入文件失败: {e}")
        sys.exit(1)

    elapsed_time = time.time() - start_time

    print("\n" + "=" * 60)
    print("处理完成!")
    print("=" * 60)

    print(f"\n统计信息:")
    print(f"  前者规则总数: {total_rules}")
    print(f"    - domainset 格式: {format_stats['domainset']} 条")
    print(f"    - rule-set 格式: {format_stats['rule-set']} 条")
    print(f"  自定义规则数: {custom_total}")
    print(f"  未被覆盖规则数: {total_not_covered}")
    print(f"  覆盖率: {coverage_rate:.2f}%")
    print(f"  处理耗时: {elapsed_time:.2f} 秒")
    print(f"  输出文件: {output_path}")


if __name__ == "__main__":
    main()
