# 小红书自动化登录项目

使用 Python + uv + Playwright 实现的自动化登录小红书项目，通过 AdsPower 指纹浏览器和 getnum.com 获取手机号及验证码完成登录。

## 功能特性

- 通过 AdsPower API 启动指纹浏览器
- 自动检测小红书登录窗口
- 从 getnum.com 获取手机号和验证码
- 自动完成登录流程
- 支持验证码获取失败重试机制

## 项目结构

```
Demo1/
├── pyproject.toml          # uv 项目配置文件
├── README.md               # 项目说明文档
├── src/
│   ├── __init__.py
│   ├── main.py            # 主程序入口
│   ├── browser/
│   │   ├── __init__.py
│   │   └── ads_power.py   # AdsPower API 浏览器管理
│   ├── xiaohongshu/
│   │   ├── __init__.py
│   │   └── login.py       # 小红书登录流程
│   ├── getnum/
│   │   ├── __init__.py
│   │   └── handler.py     # getnum.com 操作处理
│   └── utils/
│       ├── __init__.py
│       └── logger.py      # 日志工具
```

## 安装依赖

```bash
# 安装 uv（如果尚未安装）
pip install uv

# 安装项目依赖
uv sync

# 安装 Playwright 浏览器
uv run playwright install chromium
```

## 使用方法

```bash
# 方式1: 使用根目录的 run.py 脚本（推荐）
uv run python run.py

# 方式2: 直接运行 src/main.py
uv run python -m src.main
```

## 配置说明

### AdsPower API 配置

需要在 `src/browser/ads_power.py` 中配置 AdsPower API 的相关参数：
- API 地址
- 用户 ID
- 浏览器配置文件 ID

### GetNum 账号配置

在 `src/getnum/handler.py` 中已配置默认账号：
- 用户名：admin
- 密码：admin

## 注意事项

1. 所有需要定位页面元素的地方都标记为 `TODO`，需要根据实际页面结构补充 XPath 或选择器
2. 验证码等待时间默认为 200 秒，可根据实际情况调整
3. 建议在运行前确保 AdsPower 服务正常运行
4. 登录成功后浏览器状态会自动保存

## 开发说明

本项目采用面向对象设计，各模块独立可维护：
- `browser/ads_power.py`: 浏览器管理
- `xiaohongshu/login.py`: 小红书登录逻辑
- `getnum/handler.py`: 手机号和验证码获取
- `utils/logger.py`: 日志记录工具

