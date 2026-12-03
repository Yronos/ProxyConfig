"""旧订阅路径兼容：旧数据集继续更新，完整规则使用 .full.yaml 明确区分。"""
from copy import deepcopy


def preserve_provider(outputs, behavior):
    outputs = deepcopy(outputs)
    main = outputs[0]
    if not behavior or main['behavior'] == behavior:
        return outputs
    suffix = '.domain.yaml' if behavior == 'domain' else '.ipcidr.yaml'
    legacy = next((item for item in outputs[1:] if item['suffix'] == suffix), None)
    if legacy is None and behavior == 'domain':
        # 旧 domain 数据集只有标记时，改用真实 IP 子集；报告要求客户端调整 behavior。
        legacy = next((item for item in outputs[1:] if item['behavior'] == 'ipcidr'), None)
        if legacy is not None:
            legacy['previous_behavior'] = behavior
    if legacy is None:
        # 清理后若已无旧类型，必须暴露 behavior 变化，不能填假域名凑出 MRS。
        main['previous_behavior'] = behavior
        return outputs
    main['suffix'] = '.full.yaml'
    legacy['suffix'] = '.yaml'
    legacy['compatibility'] = True
    legacy['complete_suffix'] = '.full.yaml'
    return outputs
