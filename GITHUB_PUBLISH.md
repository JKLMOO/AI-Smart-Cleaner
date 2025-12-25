# GitHub 发布指南

按照以下步骤将 AI-Smart-Cleaner 发布到 GitHub:

## 📋 准备工作

1. **确认项目状态**
   - ✅ `.gitignore` 已创建
   - ✅ `README_GITHUB.md` 已创建(用作 GitHub 主页)
   - ✅ 所有核心文件已就绪

2. **需要排除的文件** (已在 .gitignore 中)
   - 虚拟环境 (`venv_gpu/`, `venv_gpu_312/`)
   - AI 模型文件 (太大,用户自己下载)
   - 测试文件和临时文件
   - 编译缓存

## 🚀 发布步骤

### 步骤 1: 初始化 Git (如果尚未初始化)

```bash
cd E:\AI-Smart-Cleaner
git init
```

### 步骤 2: 添加文件

```bash
# 添加所有文件(会自动排除 .gitignore 中的文件)
git add .

# 查看将要提交的文件
git status
```

### 步骤 3: 创建首次提交

```bash
git commit -m "Initial commit: AI Smart Cleaner v1.0"
```

### 步骤 4: 在 GitHub 创建仓库

1. 访问 https://github.com/new
2. 填写信息:
   - **Repository name**: `AI-Smart-Cleaner`
   - **Description**: `基于 Qwen2.5 本地大模型的智能 C 盘清理工具`
   - **Public** 或 **Private** (根据需要选择)
   - **不要**勾选 "Add README" (我们已有 README)
3. 点击 "Create repository"

### 步骤 5: 连接远程仓库

```bash
# 替换 YOUR_USERNAME 为您的 GitHub 用户名
git remote add origin https://github.com/YOUR_USERNAME/AI-Smart-Cleaner.git

# 设置主分支名称
git branch -M main
```

### 步骤 6: 推送到 GitHub

```bash
git push -u origin main
```

### 步骤 7: 将 README_GITHUB.md 重命名为 README.md

在 GitHub 网页上:
1. 重命名 `README_GITHUB.md` → `README.md`
2. 删除或重命名原来的详细版 `README.md` → `USAGE.md` (用户详细指南)

或使用命令:
```bash
git mv README.md USAGE.md
git mv README_GITHUB.md README.md
git commit -m "Update README for GitHub"
git push
```

## 📝 后续更新

当需要更新项目时:

```bash
# 添加更改
git add .

# 提交更改
git commit -m "描述您的更改"

# 推送到 GitHub
git push
```

## 🎯 发布 Release (可选)

创建正式版本:

1. 在 GitHub 仓库页面,点击 "Releases"
2. 点击 "Create a new release"
3. 填写:
   - **Tag version**: `v1.0.0`
   - **Release title**: `AI Smart Cleaner v1.0.0`
   - **Description**: 列出主要功能和特性
4. (可选) 上传打包好的 EXE 文件到 Assets
5. 点击 "Publish release"

## ⚠️ 重要提示

### 模型文件说明

由于 GitHub 单文件限制 100MB,AI 模型文件 (约 1GB) 不能直接上传。

**解决方案**:
1. 在 README 中提供模型下载链接
2. 用户需自行下载并放入 `models/` 目录
3. 或使用 Git LFS (Large File Storage) - 但有存储限制

### 模型下载链接

在 README 中添加:
```markdown
## 下载模型

请从以下地址下载 AI 模型:
- [Hugging Face](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF)
- [ModelScope](https://modelscope.cn/models/Qwen/Qwen2.5-1.5B-Instruct-GGUF)

下载 `qwen2.5-1.5b-instruct-q4_k_m.gguf` 并放入 `models/` 目录
```

## 📸 添加截图 (建议)

1. 运行程序并截取主界面图
2. 放入项目的 `screenshots/` 目录
3. 在 README 中引用:
   ```markdown
   ![主界面](screenshots/main.png)
   ```

## ✅ 发布检查清单

- [ ] `.gitignore` 文件已创建
- [ ] README 已准备好
- [ ] 代码已测试运行
- [ ] 敏感信息已移除
- [ ] 许可证文件已添加
- [ ] 已创建 GitHub 仓库
- [ ] 代码已推送到 GitHub
- [ ] README 中已说明如何下载模型
- [ ] (可选) 已添加截图
- [ ] (可选) 已创建 Release

---

**祝发布顺利! 🎉**
