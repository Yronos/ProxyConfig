"""内容指纹：保留规则顺序、选项和大小写，仅识别明确的日期注释字段。"""
import hashlib
import json
from pathlib import Path
import re


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def digest(value):
    return hashlib.sha256(value if isinstance(value, bytes) else encoded(value)).hexdigest()


def rule_data(rules, *, original=False):
    return [[r.kind, r.value, list(r.options), *([r.original] if original else [])] for r in rules]


def implementation(stage):
    """代码内容而非 Git SHA 作版本；改文档不会使计算缓存失效。"""
    base = Path(__file__).parent
    paths = [base / "model.py", base / "fingerprints.py", base / "cache.py", base / "pipeline.py"]
    if stage == "filter":
        paths += list((base / "filter").rglob("*.py"))
        paths += [base / "filter/cidr/operate.mjs", base / "filter/cidr/package-lock.json"]
    else:
        paths += list((base / "convert").glob("*.py"))
        paths += [base.parents[1] / app / "convert.py" for app in ("mihomo", "sing-box")]
        paths += [base / "compiler.py"]
    return digest({str(path.relative_to(base.parents[1])): digest(path.read_bytes())
                   for path in sorted(paths) if path.is_file()})


# 仅匹配整行的已知日期注释。URL 中的 last updated、许可证、规则值均保留。
_DATE_COMMENT = re.compile(
    r"^(?P<label>\s*(?:#|//|;)\s*(?:last updated|updated|generated at|generated on|"
    r"更新时间|更新日期|生成时间)\s*[:：]\s*)"
    r"\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?"
    r"(?:Z|[+-]\d{2}:?\d{2}|\s*(?:UTC|GMT)(?:[+-]\d{1,2})?)?)?\s*$", re.I)


def stable_text(data):
    """返回用于日期噪音比较的 bytes；无法解码的二进制原样返回。"""
    try:
        text = data.decode("utf-8") if isinstance(data, bytes) else data
    except UnicodeDecodeError:
        return data
    # 不重新排序，不统一 JSON 数组，也不去掉任意注释或空白。
    return "".join(_DATE_COMMENT.sub(r"\g<label><timestamp>", line.rstrip("\r\n"))
                   + line[len(line.rstrip("\r\n")):] for line in text.splitlines(keepends=True)).encode("utf-8")
