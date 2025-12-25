# AI 分析策略改进说明

## 问题诊断

原有的 AI 分析策略存在以下问题:

1. **判断逻辑混乱**: 虽然提到了"路径包含 Cache/Temp/updater 应该标记为安全",但这个规则没有明确的优先级
2. **扩展名优先**: AI 可能会首先看到 `.exe` 或 `.dll` 扩展名就误判为高危文件
3. **规则不够明确**: 缺乏清晰的判断流程和示例

## 改进方案

### 🎯 核心改进:路径优先于扩展名

新的 prompt 采用**三级优先级**判断策略:

### ✅ 第一优先级: 安全可删 (Risk 0-3)

**触发条件**: 路径包含以下任一关键词

- `Cache`, `cache`, `CACHE` (缓存目录)
- `Temp`, `temp`, `tmp`, `TMP` (临时目录)
- `updater`, `Updater`, `Update` (更新器目录)  
- `installer`, `Installer`, `Install` (安装器目录)
- `pending`, `Pending` (待处理目录)
- `backup`, `Backup`, `bak` (备份目录)
- `download`, `Download`, `Downloads` (下载目录)
- `logs`, `Logs`, `log` (日志目录)

**关键点**: 即使文件是 `.exe`, `.dll`, `.sys`,只要在上述目录中,都应标记为 `safe: true, risk_level: 0-3`

**原因**: 这些路径下的可执行文件通常是:
- 旧版本的更新器/安装器
- 缓存的临时程序
- 待删除的备份文件

### ⚠️ 第二优先级: 高危文件 (Risk 8-10)

**同时满足**以下条件才标记为高危:

1. 路径在核心系统/程序目录: `C:\Windows\System32`, `C:\Program Files\[软件]\Application`, `C:\Program Files\[软件]\bin`
2. 文件名是主程序: `chrome.exe`, `python.exe`, `notepad.exe` 等
3. 路径中**不包含** Cache/Temp/updater 等关键词

### ⚙️ 第三优先级: 中危文件 (Risk 4-7)

其他情况下的应用程序文件

## 实际示例

### 示例 1: Chrome 更新器 ✅ 安全可删

```
路径: C:\Users\xxx\AppData\Local\Google\Chrome\Update\1.3.36.82\chrome_updater.exe
判断: 路径包含 'Update' → safe: true, risk_level: 1
理由: "Chrome 更新器缓存,可安全删除"
```

### 示例 2: Word 主程序 ⚠️ 不可删

```
路径: C:\Program Files\Microsoft Office\Office16\WINWORD.EXE
判断: 核心程序目录 + 主程序 → safe: false, risk_level: 10
理由: "Word 主程序,不可删除"
```

### 示例 3: 安装包缓存 ✅ 安全可删

```
路径: C:\ProgramData\Package Cache\{xxxxx}\vcredist_x64.exe
判断: 路径包含 'Cache' → safe: true, risk_level: 2
理由: "安装包缓存,可安全删除"
```

## 技术实现

修改文件: `cleaner_core.py`  
修改方法: `AIAnalyzer.analyze_file()`  
修改行数: 第 192-247 行

## 预期效果

1. **更准确的判断**: AI 会优先检查路径特征,避免误判
2. **更安全的清理**: 不会误删系统关键文件
3. **更智能的识别**: 能正确识别各种缓存、临时文件、更新器等

## 验证

- ✅ 文件语法正确,可以正常导入
- ✅ Prompt 逻辑清晰,有明确的优先级
- ✅ 包含具体示例,帮助 AI 理解判断规则

## 后续建议

如果发现 AI 仍然误判某些特定类型的文件,可以:

1. 在"第一优先级"中添加更多路径关键词
2. 增加更多示例到 prompt 中
3. 调整 `temperature` 参数(当前为 0.1,已经很低)

---

**改进完成时间**: 2025-12-23  
**修改者**: AI Assistant
