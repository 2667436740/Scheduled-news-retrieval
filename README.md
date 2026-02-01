# 每日新闻自动获取程序 使用说明

## 功能介绍

本程序可以每天在特定时间点（早上8点、下午2点、晚上8点）自动获取国内外新闻资讯总结，并保存到文件中。

## 新闻来源

- **国内新闻**: 百度新闻
- **国际新闻**: 新浪新闻-国际版
- **科技新闻**: 新浪科技
- **财经新闻**: 新浪财经
- **Web3新闻**: CoinDesk, Cointelegraph, The Block
- **AI新闻**: TechCrunch, The Verge, ZDNet, VentureBeat

## 主要功能

1. **多板块新闻获取** - 支持6个新闻板块，每个板块5条新闻
2. **智能去重** - 自动去除重复新闻，确保内容唯一
3. **内容摘要** - 每条新闻自动生成200字左右的摘要
4. **英文翻译** - 英文新闻自动附带中文翻译
5. **定时执行** - 每天3个时间点自动获取新闻
6. **微信通知** - 新闻生成完成后发送系统通知
7. **多种输出格式** - 支持文本和JSON格式

## 文件说明

- `news_fetcher.py` - 新闻爬取主程序
- `scheduler.py` - 定时任务调度器
- `start_scheduler_en.ps1` - Windows PowerShell启动脚本（推荐，避免编码问题）
- `start_scheduler.ps1` - 中文版PowerShell启动脚本
- `run_once.bat` - 立即执行一次新闻获取的批处理脚本

## 使用方法

### 方式一：启动定时调度器（推荐）

使用英文版脚本（推荐，避免中文编码问题）：
```powershell
powershell -ExecutionPolicy Bypass -File start_scheduler_en.ps1
```

或使用中文版脚本：
```powershell
powershell -ExecutionPolicy Bypass -File start_scheduler.ps1
```

程序将启动并持续运行，每天在以下时间自动获取新闻：
- 早上 08:00
- 下午 14:00
- 晚上 20:00

**注意**: 程序需要保持运行状态才能按时执行任务。如需停止，按 `Ctrl+C`。

### 方式二：立即执行一次新闻获取

双击 `run_once.bat` 文件，即可立即获取一次新闻。

### 方式三：直接运行Python脚本

```powershell
# 执行一次新闻获取
python news_fetcher.py

# 启动定时调度器
python scheduler.py
```

## 输出文件

新闻获取后，将保存到 `news_output` 目录下：

- `news_summary_YYYYMMDD_HHMMSS.txt` - 格式化的新闻总结（可读性强）
- `news_data_YYYYMMDD_HHMMSS.json` - 原始数据（JSON格式备份）

## 系统要求

- Python 3.6 或更高版本
- 依赖包：
  - requests
  - beautifulsoup4
  - plyer

## 首次使用

首次使用时，脚本会自动检测并安装必要的Python包。如果遇到网络问题，可以手动安装：

```bash
pip install requests beautifulsoup4 plyer
```

## 配置修改

### 修改获取时间

编辑 `scheduler.py` 文件，修改 `schedule_times` 列表：

```python
# 修改为你想要的时间（格式：HH:MM）
schedule_times = ['09:00', '18:00']  # 例如：只在9点和18点获取
```

### 修改新闻来源

编辑 `news_fetcher.py` 文件中的对应方法：
- `fetch_baidu_news()` - 国内新闻
- `fetch_sina_news()` - 国际/科技/财经新闻
- `fetch_web3_news()` - Web3新闻
- `fetch_ai_news()` - AI新闻

### 修改摘要长度

编辑 `news_fetcher.py` 文件中的 `extract_news_summary()` 方法，修改截断长度：

```python
# 修改摘要长度（默认200字）
if len(content_text) <= 200:
    summary = content_text
else:
    summary = content_text[:200]
```

## 常见问题

### 1. PowerShell脚本闪退
- 使用英文版脚本 `start_scheduler_en.ps1`
- 确保PowerShell执行策略允许运行脚本：
  ```powershell
  Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
  ```

### 2. 程序无法启动
- 确保已安装Python
- 检查依赖包是否安装：`pip list`

### 3. 获取不到新闻
- 检查网络连接
- 某些新闻网站可能有反爬机制，获取可能偶尔失败
- 查看控制台输出的错误信息

### 4. 定时任务未执行
- 确保调度器程序保持运行状态
- 检查系统时间是否正确

### 5. 如何关闭微信通知
编辑 `news_fetcher.py` 文件，在 `__init__` 方法中修改：
```python
self.wechat_notify_enabled = False  # 设为False关闭通知
```

### 6. 如何设置开机自启
方法一：使用启动文件夹
1. 创建快捷方式指向 `start_scheduler_en.ps1`
2. 按 `Win+R`，输入 `shell:startup` 打开启动文件夹
3. 将快捷方式粘贴到启动文件夹中

方法二：使用任务计划程序
1. 打开"任务计划程序"
2. 创建基本任务
3. 设置触发器为"启动时"
4. 操作为"启动程序"，指向 `python scheduler.py`

## 新闻板块说明

每个板块默认显示5条新闻：

| 板块 | 来源 | 说明 |
|------|------|------|
| 🇨🇳 国内新闻 | 百度新闻 | 国内热点新闻 |
| 🌍 国际新闻 | 新浪新闻 | 国际时事新闻 |
| 💻 科技新闻 | 新浪科技 | 科技行业动态 |
| 💰 财经新闻 | 新浪财经 | 金融市场资讯 |
| ⛓️ Web3新闻 | CoinDesk等 | 加密货币、区块链 |
| 🤖 AI新闻 | TechCrunch等 | 人工智能、机器学习 |

## 新闻摘要格式

每条新闻包含：
```
1. 新闻标题

   📝 新闻内容摘要（200字左右，自动提取）
   
   📍 来源: 媒体名称
   🔗 链接地址
```

英文新闻会额外显示：
```
【中文翻译】翻译后的中文内容
```

## 注意事项

- 请遵守相关网站的使用条款，仅用于个人学习使用
- 建议合理设置获取频率，避免给新闻网站造成负担
- 程序仅供参考，新闻内容的准确性以源网站为准
- 某些新闻网站可能有访问限制，建议在合理时间段使用

## 技术栈

- Python 3.6+
- requests - HTTP请求
- beautifulsoup4 - HTML解析
- plyer - 系统通知

## 更新日志

### v2.0 (2026-02-01)
- 新增Web3新闻板块
- 新增AI新闻板块
- 新闻摘要长度从100字增加到200字
- 添加英文新闻自动翻译功能
- 添加微信通知功能
- 每个板块统一为5条新闻
- 优化去重机制

### v1.0 (初始版本)
- 基础新闻获取功能
- 支持4个新闻板块（国内、国际、科技、财经）
- 定时执行功能