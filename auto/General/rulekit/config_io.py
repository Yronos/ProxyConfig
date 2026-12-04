"""只读取数据的 YAML/JSON 配置入口；拒绝重复键和不安全标签。"""
import json
from pathlib import Path
import re


def read_config(path):
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8-sig")
        if path.suffix.lower() == '.json':
            return json.loads(text)
        if path.suffix.lower() not in {'.yaml', '.yml'}:
            raise ValueError('配置扩展名必须是 .yaml、.yml 或 .json')
        try:
            import yaml
        except ImportError as error:
            raise ValueError('读取 YAML 需要 PyYAML：python -m pip install -r auto/General/requirements.txt') from error

        class ConfigLoader(yaml.SafeLoader):
            pass

        # on/off/yes/no 和日期按字符串读取，避免域名、策略名被隐式转换。
        ConfigLoader.yaml_implicit_resolvers = {
            key: [(tag, regex) for tag, regex in values
                  if tag not in {'tag:yaml.org,2002:bool', 'tag:yaml.org,2002:timestamp'}]
            for key, values in yaml.SafeLoader.yaml_implicit_resolvers.items()
        }
        ConfigLoader.add_implicit_resolver('tag:yaml.org,2002:bool',
                                         re.compile(r'^(?:true|false|True|False|TRUE|FALSE)$'), list('tTfF'))

        def mapping(loader, node, deep=False):
            result = {}
            for key_node, value_node in node.value:
                key = loader.construct_object(key_node, deep=deep)
                if not isinstance(key, str):
                    raise ValueError(f'第 {key_node.start_mark.line + 1} 行：配置键必须是字符串')
                if key in result:
                    raise ValueError(f'第 {key_node.start_mark.line + 1} 行：重复字段 {key}')
                result[key] = loader.construct_object(value_node, deep=deep)
            return result

        ConfigLoader.add_constructor('tag:yaml.org,2002:map', mapping)
        try:
            return yaml.load(text, Loader=ConfigLoader)
        except yaml.YAMLError as error:
            raise ValueError(str(error)) from error
    except (OSError, ValueError, RecursionError) as error:
        raise ValueError(f'无法读取配置 {path}: {error}') from error


def default_pipeline(root):
    """旧 JSON checkout 仍可供回归和历史回退使用。"""
    folder = Path(root) / 'auto/General/config'
    return folder / ('pipeline.yaml' if (folder / 'pipeline.yaml').is_file() else 'pipeline.json')
