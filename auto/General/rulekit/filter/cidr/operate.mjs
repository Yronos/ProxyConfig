// 仅执行集合运算。下载、输入解析、缓存和输出由 Python 公共层负责。
// stdin/stdout JSON 协议使两个应用可复用；无需每个厂商启动独立下载流程。
import { exclude, merge } from 'fast-cidr-tools';

export function operate(source, reference, operation) {
  if (!['difference', 'intersection'].includes(operation)) {
    throw new Error(`Unknown CIDR operation: ${operation}`);
  }
  const result = [];
  for (const ipv6 of [false, true]) {
    const a = source.filter(value => value.includes(':') === ipv6);
    const b = reference.filter(value => value.includes(':') === ipv6);
    if (!a.length) continue;
    // A ∩ B = A \ (A \ B)。contains 返回包含关系，不应当用作集合交集。
    const difference = b.length ? exclude(a, b) : a;
    const values = operation === 'difference' ? difference : exclude(a, difference);
    result.push(...merge(values));
  }
  return result;
}

if (process.argv[1] && import.meta.url === (await import('node:url')).pathToFileURL(process.argv[1]).href) {
  try {
    let input = '';
    for await (const chunk of process.stdin) input += chunk;
    const { source, reference, operation } = JSON.parse(input);
    process.stdout.write(JSON.stringify(operate(source, reference, operation)));
  } catch (error) {
    console.error(error.stack);
    process.exitCode = 1;
  }
}
