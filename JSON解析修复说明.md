# JSON 解析修复说明文档

## 问题描述

**现象**: 扫描结果全部显示 Risk 5，错误信息 `Expecting value: line 1 column 1`

**原因**: Qwen 模型输出包含非 JSON 字符：
- Markdown 代码块标记 (\`\`\`json)
- 开场白文字
- 结尾说明文字

## 修复方案

### 修改前（脆弱）

```python
c = output['choices'][0]['message']['content'].replace("```json","").replace("```","").strip()
ar = json.loads(c)  # ❌ 如果有开场白或结尾说明会失败
```

### 修复后（健壮）

```python
content = output['choices'][0]['message']['content']

# 1. 清理 Markdown 标记
clean_content = content.replace("```json", "").replace("```", "").strip()

# 2. 正则表达式提取 JSON
json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
match = re.search(json_pattern, clean_content)

if match:
    json_str = match.group(0)
    ar = json.loads(json_str)
else:
    ar = json.loads(clean_content)  # 回退到原逻辑
```

## 支持的格式

✅ 标准 JSON
✅ 带 ```json 标记
✅ 带开场白："这是一个缓存文件... {"safe": true, ...}"
✅ 带结尾说明：{"safe": true, ...} 建议删除。
✅ 复杂混合格式

## 改进点

1. **正则提取**: 查找第一个有效 JSON 对象
2. **错误分类**: 区分 JSONDecodeError 和其他异常
3. **调试日志**: 记录原始输出前200字符便于排查

## 文件位置

- 修改文件: `cleaner_core.py`
- 修改方法: `AIAnalyzer.analyze_file()`
- 修改行数: 第 240-267 行

## 使用验证

运行 `python main_ui.py` 扫描文件，Risk 5 错误应该消失。
