# Web Scraper Demo

一个完整的Python网页爬虫示例项目，展示了爬虫开发的最佳实践和完整项目结构。

## 项目特色

- 🚀 **完整功能**: 支持多页面爬取、数据存储、错误处理
- 📁 **规范结构**: 遵循Python项目最佳实践
- 📝 **详细文档**: 包含使用说明和代码注释
- 🔧 **灵活配置**: 支持自定义配置
- 📊 **数据处理**: 支持多种数据格式输出

## 快速开始

### 环境要求

- Python 3.7+
- pip (Python包管理器)

### 安装步骤

1. 克隆项目：
```bash
git clone https://github.com/interesmazing/web-scraper-demo.git
cd web-scraper-demo
```

2. 安装依赖：
```bash
pip install -r requirements.txt
```

3. 运行示例：
```bash
python scraper.py
```

## 项目结构

```
web-scraper-demo/
├── scraper.py          # 主爬虫程序
├── config.py           # 配置文件
├── utils.py            # 工具函数
├── requirements.txt    # 依赖包列表
├── LICENSE            # MIT许可证
├── README.md          # 项目说明文档
├── data/              # 数据存储目录
│   └── .gitkeep
└── examples/          # 示例代码目录
    └── basic_usage.py
```

## 功能特性

### 核心功能

- ✅ 网页内容抓取
- ✅ 多页面遍历
- ✅ 数据清洗和格式化
- ✅ 错误处理和重试机制
- ✅ 请求延迟控制
- ✅ 日志记录

### 数据输出

- 💾 JSON文件
- 📄 CSV文件
- 🗄️ SQLite数据库

## 使用示例

### 基本使用

```python
from scraper import WebScraper

# 创建爬虫实例
scraper = WebScraper()

# 抓取单个页面
url = "https://example.com"
data = scraper.scrape_page(url)

# 保存数据
scraper.save_to_json(data, "output.json")
```

### 高级配置

```python
from scraper import WebScraper
from config import ScraperConfig

# 自定义配置
config = ScraperConfig(
    delay=2.0,              # 请求延迟(秒)
    timeout=10,             # 超时时间(秒)
    retry_times=3,          # 重试次数
    user_agent="Custom Bot" # 用户代理
)

# 使用配置创建爬虫
scraper = WebScraper(config)
```

## 配置文件说明

### config.py

```python
class ScraperConfig:
    delay: float = 1.0              # 请求间隔时间
    timeout: int = 30               # 请求超时时间
    retry_times: int = 3            # 失败重试次数
    user_agent: str = "WebScraper"  # 用户代理字符串
    max_pages: int = 100            # 最大爬取页面数
```

## 扩展开发

### 添加新的数据处理器

```python
from utils import DataProcessor

class MyDataProcessor(DataProcessor):
    def process(self, raw_data):
        # 自定义数据处理逻辑
        processed_data = self.clean_html(raw_data)
        return self.extract_info(processed_data)
```

### 自定义存储方式

```python
class MyStorage:
    def save(self, data, filename):
        # 实现自定义存储逻辑
        pass
```

## 注意事项

⚠️ **法律声明**: 请确保您有权爬取目标网站的数据，遵守网站的robots.txt规则和相关法律法规。

💡 **最佳实践**:
- 设置合理的请求延迟，避免给目标服务器造成负担
- 遵守网站的robots.txt规则
- 处理异常情况，确保程序稳定性
- 尊重版权和隐私政策

## 贡献指南

欢迎提交Issue和Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

## 更新日志

### v1.0.0 (2024-01-XX)
- 🎉 项目初始化
- ✅ 基础爬虫功能实现
- 📚 完整文档编写
- 🏗️ 项目结构搭建

## 联系方式

如有问题或建议，欢迎通过GitHub Issues联系！

---

⭐ **如果这个项目对你有帮助，请给个Star！**