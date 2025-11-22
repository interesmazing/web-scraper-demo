"""
工具函数模块
"""
import re
import json
import csv
import sqlite3
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional, Union
from urllib.parse import urljoin, urlparse
import time
from datetime import datetime

class DataProcessor:
    """数据处理类"""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """清理文本"""
        if not text:
            return ""
        
        # 移除多余的空白字符
        text = re.sub(r'\s+', ' ', text)
        # 移除特殊字符
        text = re.sub(r'[\r\n\t]', ' ', text)
        # 去除首尾空格
        return text.strip()
    
    @staticmethod
    def extract_emails(text: str) -> List[str]:
        """提取邮箱地址"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        return re.findall(email_pattern, text)
    
    @staticmethod
    def extract_urls(text: str) -> List[str]:
        """提取URL"""
        url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        return re.findall(url_pattern, text)
    
    @staticmethod
    def extract_phone_numbers(text: str) -> List[str]:
        """提取电话号码"""
        phone_pattern = r'\b(?:\+?\d{1,3}[-.]?)?\(?\d{3}\)?[-.]?\d{3}[-.]?\d{4}\b'
        return re.findall(phone_pattern, text)

class URLManager:
    """URL管理类"""
    
    def __init__(self):
        self.visited_urls: set = set()
        self.url_queue: List[str] = []
    
    def add_url(self, url: str) -> bool:
        """添加URL到队列"""
        if url and url not in self.visited_urls and url not in self.url_queue:
            self.url_queue.append(url)
            return True
        return False
    
    def add_urls(self, urls: List[str]) -> int:
        """批量添加URL"""
        added_count = 0
        for url in urls:
            if self.add_url(url):
                added_count += 1
        return added_count
    
    def get_next_url(self) -> Optional[str]:
        """获取下一个URL"""
        if self.url_queue:
            url = self.url_queue.pop(0)
            self.visited_urls.add(url)
            return url
        return None
    
    def mark_visited(self, url: str):
        """标记URL为已访问"""
        self.visited_urls.add(url)
    
    def get_visited_count(self) -> int:
        """获取已访问URL数量"""
        return len(self.visited_urls)
    
    def get_queue_size(self) -> int:
        """获取队列大小"""
        return len(self.url_queue)
    
    def is_visited(self, url: str) -> bool:
        """检查URL是否已访问"""
        return url in self.visited_urls
    
    @staticmethod
    def is_valid_url(url: str) -> bool:
        """验证URL是否有效"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    @staticmethod
    def normalize_url(base_url: str, relative_url: str) -> str:
        """规范化URL"""
        return urljoin(base_url, relative_url)

class StorageManager:
    """存储管理类"""
    
    def __init__(self, output_dir: str = "data"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def save_to_json(self, data: Any, filename: str):
        """保存为JSON文件"""
        filepath = self.output_dir / f"{filename}.json"
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            logging.error(f"保存JSON失败: {e}")
            return False
    
    def save_to_csv(self, data: List[Dict], filename: str):
        """保存为CSV文件"""
        if not data:
            return False
        
        filepath = self.output_dir / f"{filename}.csv"
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(data)
            return True
        except Exception as e:
            logging.error(f"保存CSV失败: {e}")
            return False
    
    def save_to_sqlite(self, data: List[Dict], table_name: str):
        """保存到SQLite数据库"""
        if not data:
            return False
        
        db_path = self.output_dir / "scraped_data.db"
        try:
            conn = sqlite3.connect(db_path)
            
            # 将数据转换为DataFrame并保存
            import pandas as pd
            df = pd.DataFrame(data)
            df.to_sql(table_name, conn, if_exists='replace', index=False)
            
            conn.close()
            return True
        except Exception as e:
            logging.error(f"保存到SQLite失败: {e}")
            return False
    
    def get_output_path(self, filename: str) -> Path:
        """获取输出文件路径"""
        return self.output_dir / filename

class LoggerManager:
    """日志管理类"""
    
    @staticmethod
    def setup_logger(name: str = "scraper", log_file: Optional[str] = None, level: str = "INFO"):
        """设置日志记录器"""
        logger = logging.getLogger(name)
        
        # 设置日志级别
        log_level = getattr(logging, level.upper(), logging.INFO)
        logger.setLevel(log_level)
        
        # 如果已经有处理器，先清除
        logger.handlers.clear()
        
        # 创建格式器
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        # 文件处理器
        if log_file:
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        
        return logger

class RateLimiter:
    """速率限制器"""
    
    def __init__(self, delay: float = 1.0):
        self.delay = delay
        self.last_request_time = 0
    
    def wait(self):
        """等待以确保请求间隔"""
        current_time = time.time()
        time_since_last_request = current_time - self.last_request_time
        
        if time_since_last_request < self.delay:
            sleep_time = self.delay - time_since_last_request
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()

class Timer:
    """计时器类"""
    
    def __init__(self):
        self.start_time = None
        self.end_time = None
    
    def start(self):
        """开始计时"""
        self.start_time = time.time()
        return self
    
    def stop(self):
        """停止计时"""
        self.end_time = time.time()
        return self
    
    def elapsed(self) -> float:
        """获取经过的时间"""
        if self.start_time is None:
            return 0.0
        
        end_time = self.end_time if self.end_time else time.time()
        return end_time - self.start_time
    
    def format_elapsed(self) -> str:
        """格式化显示经过的时间"""
        elapsed = self.elapsed()
        
        if elapsed < 60:
            return f"{elapsed:.2f} seconds"
        elif elapsed < 3600:
            minutes = int(elapsed // 60)
            seconds = int(elapsed % 60)
            return f"{minutes}m {seconds}s"
        else:
            hours = int(elapsed // 3600)
            minutes = int((elapsed % 3600) // 60)
            return f"{hours}h {minutes}m"

# 常用工具函数
def create_timestamp() -> str:
    """创建时间戳"""
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def truncate_text(text: str, max_length: int = 100) -> str:
    """截断文本"""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."

def format_file_size(size_in_bytes: int) -> str:
    """格式化文件大小"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_in_bytes < 1024.0:
            return f"{size_in_bytes:.1f} {unit}"
        size_in_bytes /= 1024.0
    return f"{size_in_bytes:.1f} TB"