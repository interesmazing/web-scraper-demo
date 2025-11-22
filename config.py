"""
配置文件 - 爬虫设置
"""
from dataclasses import dataclass
from typing import Optional

@dataclass
class ScraperConfig:
    """爬虫配置类"""
    
    # 请求设置
    delay: float = 1.0              # 请求间隔时间(秒)
    timeout: int = 30               # 请求超时时间(秒)
    retry_times: int = 3            # 失败重试次数
    
    # 用户代理
    user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    
    # 爬取限制
    max_pages: int = 100            # 最大爬取页面数
    max_depth: int = 3              # 最大爬取深度
    
    # 存储设置
    output_dir: str = "data"        # 输出目录
    save_format: str = "json"       # 保存格式: json, csv, both
    
    # 日志设置
    log_level: str = "INFO"         # 日志级别
    log_file: Optional[str] = None  # 日志文件路径
    
    # 代理设置
    use_proxy: bool = False         # 是否使用代理
    proxy_url: Optional[str] = None # 代理地址
    
    def __post_init__(self):
        """初始化后处理"""
        if self.delay < 0.1:
            self.delay = 0.1  # 最小延迟0.1秒
        
        if self.timeout < 5:
            self.timeout = 5  # 最小超时5秒
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'delay': self.delay,
            'timeout': self.timeout,
            'retry_times': self.retry_times,
            'user_agent': self.user_agent,
            'max_pages': self.max_pages,
            'max_depth': self.max_depth,
            'output_dir': self.output_dir,
            'save_format': self.save_format,
            'log_level': self.log_level,
            'use_proxy': self.use_proxy,
        }

# 默认配置
DEFAULT_CONFIG = ScraperConfig()

# 礼貌爬虫配置(更慢的爬取速度)
POLITE_CONFIG = ScraperConfig(
    delay=3.0,
    timeout=60,
    retry_times=5,
    max_pages=50,
    user_agent="PoliteWebScraper/1.0 (Respectful Bot)"
)

# 快速爬虫配置(测试用)
FAST_CONFIG = ScraperConfig(
    delay=0.5,
    timeout=15,
    retry_times=2,
    max_pages=20
)