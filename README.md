# 自动关机管理器 - Auto Shutdown Manager

一个用于自动管理云端实例定时关机的 Python 工具，支持多个实例设置不同的延迟时间。

## 功能特性

- 🎯 **多实例支持**: 同时管理多个云端实例
- ⏱️ **独立计时**: 每个实例可以设置不同的关机延迟时间
- 🔄 **并行倒计时**: 所有实例的倒计时同时开始
- 🚦 **串行执行**: 关机操作串行执行，避免冲突
- ✅ **状态检查**: 自动检查关机状态，确保操作成功
- 📊 **进度追踪**: 实时显示关机进度和状态

## 工作原理

1. 打开浏览器访问目标页面
2. 用户手动完成登录操作
3. 列出所有可用实例
4. 用户选择需要自动关机的实例并设置延迟时间
5. 所有倒计时同时开始
6. 时间到后，实例依次加入关机队列
7. 串行执行关机操作并验证状态

## 环境要求

- Python 3.8+
- Chrome 浏览器
- ChromeDriver

## 安装步骤

### 1. 克隆项目

```bash
git clone https://github.com/your-username/auto-shutdown-manager.git
cd auto-shutdown-manager
```

### 2. 创建虚拟环境

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 安装 ChromeDriver

确保 ChromeDriver 已安装并配置到系统 PATH 中：

- **macOS**: `brew install chromedriver`
- **Linux**: `sudo apt-get install chromium-chromedriver`
- **Windows**: 从 [ChromeDriver 官网](https://sites.google.com/chromium.org/driver/) 下载

## 使用方法

```bash
python main.py
```

### 操作流程

1. 运行脚本后，浏览器会自动打开目标页面
2. 在浏览器中完成登录操作
3. 回到终端按 Enter 键继续
4. 查看列出的实例列表
5. 输入需要关机的实例编号（如 `1,3,5`）
6. 为每个选中的实例设置关机延迟时间（秒）
7. 等待倒计时结束，脚本会自动执行关机操作

### 示例

```bash
============================================
     自动关机管理器 - Auto Shutdown Manager
============================================

📌 请在浏览器中完成登录操作...
登录完成后，回到终端按 Enter 键继续

✅ 登录成功！找到 3 个实例
--------------------------------------------------
1. kcs-instance1 | ID: ackcs-001
2. kcs-instance2 | ID: ackcs-002
3. kcs-instance3 | ID: ackcs-003

请输入需要自动关机的实例编号（多个用逗号分隔，如 1,3），不需要则直接回车：
1,2

📝 请为每个实例设置关机延迟时间（秒）：
  [kcs-instance1] 设置多少秒后关机？3600
  [kcs-instance2] 设置多少秒后关机？7200

📋 已设置 2 个实例的自动关机任务
🚀 所有倒计时同时开始...
--------------------------------------------------
⏳ [kcs-instance1 | ackcs-001] 倒计时 3600 秒开始...
⏳ [kcs-instance2 | ackcs-002] 倒计时 7200 秒开始...
```

## 项目结构

```
auto-shutdown-manager/
├── main.py          # 主程序入口
├── requirements.txt # 依赖列表
└── README.md        # 项目文档
```

## 注意事项

1. 确保 Chrome 浏览器版本与 ChromeDriver 版本兼容
2. 登录操作需要手动完成，脚本不处理登录逻辑
3. 关机操作需要管理员权限，请确保登录账号有相应权限
4. 使用前请保存好实例中的重要数据
5. 脚本运行期间请保持终端和浏览器窗口打开

## License

MIT License

## Contributing

欢迎提交 Issue 和 Pull Request！

## Contact

如有问题或建议，请通过 GitHub Issues 联系。