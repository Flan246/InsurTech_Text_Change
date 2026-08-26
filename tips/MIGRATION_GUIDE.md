# 项目迁移到英文路径指南

## 为什么需要迁移？

如果项目路径或用户路径中包含中文字符（如 `C:\Users\范双双\...`），在安装某些需要编译的 Python 包时可能会遇到编码错误：
- `UnicodeDecodeError: 'utf-8' codec can't decode`
- 构建依赖失败

## 迁移步骤

### 方法1：移动整个项目（推荐）

#### 步骤1：关闭所有相关程序
- ✅ 关闭 Cursor/VS Code
- ✅ 关闭所有 cmd/PowerShell 窗口
- ✅ 确保没有 Python 进程在运行

#### 步骤2：移动项目文件夹

**当前路径：** `D:\cursor_file\InsurTech_Text_Change`

**建议新路径（选择一个）：**
- `D:\Projects\InsurTech_Text_Change`
- `D:\Dev\InsurTech_Text_Change`
- `D:\Code\InsurTech_Text_Change`
- `C:\Projects\InsurTech_Text_Change`

**操作：**
1. 在文件资源管理器中找到项目文件夹
2. **剪切**（Ctrl+X）整个 `InsurTech_Text_Change` 文件夹
3. 导航到目标位置（如 `D:\Projects\`）
4. **粘贴**（Ctrl+V）

#### 步骤3：删除旧虚拟环境并重新创建

在新的项目位置打开 **cmd**，执行：

```cmd
# 进入新项目目录
cd /d D:\Projects\InsurTech_Text_Change

# 删除旧的虚拟环境（如果存在）
rmdir /s /q venv

# 创建新的虚拟环境
python -m venv venv

# 激活虚拟环境
venv\Scripts\activate.bat

# 升级 pip
python -m pip install --upgrade pip

# 安装依赖
pip install -r requirements.txt

# 下载 NLTK 数据
python setup_nltk.py
```

#### 步骤4：在 Cursor 中重新打开项目

1. 打开 Cursor
2. File → Open Folder
3. 选择新的项目路径（如 `D:\Projects\InsurTech_Text_Change`）

---

### 方法2：只移动虚拟环境（如果项目路径已经是英文）

如果你的项目路径已经是英文（如 `D:\cursor_file\InsurTech_Text_Change`），但用户路径包含中文，可以：

#### 步骤1：在英文路径创建虚拟环境

```cmd
# 在项目目录中
cd /d D:\cursor_file\InsurTech_Text_Change

# 删除旧虚拟环境
rmdir /s /q venv

# 创建新虚拟环境（使用绝对路径避免中文路径）
python -m venv D:\Projects\venv_InsurTech

# 激活虚拟环境
D:\Projects\venv_InsurTech\Scripts\activate.bat

# 继续安装依赖...
```

**注意：** 这种方法需要记住虚拟环境的位置，不太方便。

---

## 验证迁移成功

迁移完成后，检查：

```cmd
# 1. 检查虚拟环境是否激活
where python
# 应该显示新路径下的 python.exe

# 2. 检查路径是否包含中文
echo %CD%
# 应该显示英文路径

# 3. 测试安装包
pip install numpy
# 应该能成功安装，没有编码错误
```

---

## 常见问题

### Q: 移动项目后，Git 仓库会受影响吗？
A: 不会。Git 仓库信息保存在项目文件夹内的 `.git` 目录中，会一起移动。

### Q: 需要重新配置什么吗？
A: 通常不需要。所有配置都在项目文件夹内，会一起移动。

### Q: 如果移动后还有问题怎么办？
A: 
1. 确保新路径完全是英文
2. 删除 `venv` 文件夹，重新创建虚拟环境
3. 重新安装所有依赖

---

## 推荐路径结构

```
D:\Projects\                    # 或 C:\Projects\
├── InsurTech_Text_Change\      # 项目文件夹
│   ├── venv\                   # 虚拟环境（英文路径）
│   ├── src\
│   ├── data\
│   └── ...
```

**优点：**
- ✅ 完全避免中文路径问题
- ✅ 路径简洁清晰
- ✅ 符合开发最佳实践

