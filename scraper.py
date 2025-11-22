"""
主爬虫模块
"""
import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
import time
import random
from typing import List, Dict, Optional, Any
import logging
from pathlib import Path

from config import ScraperConfig, DEFAULT_CONFIG
from utils import (
    DataProcessor, URLManager, StorageManager, 
    LoggerManager, RateLimiter, Timer
)

class WebScraper:
    """网页爬虫主类"""
    
    def __init__(self, config: Optional[ScraperConfig] = None):
        """初始化爬虫"""
        self.config = config or DEFAULT_CONFIG
        
        # 初始化组件
        self.url_manager = URLManager()
        self.storage = StorageManager(self.config.output_dir)
        self.logger = LoggerManager.setup_logger(
            "WebScraper", 
            self.config.log_file, 
            self.config.log_level
        )
        self.rate_limiter = RateLimiter(self.config.delay)
        self.data_processor = DataProcessor()
        
        # 初始化会话
        self.session = self._init_session()
        
        # 统计信息
        self.stats = {
            'pages_scraped': 0,
            'errors': 0,
            'start_time': None,
            'end_time': None
        }
        
        self.logger.info("WebScraper初始化完成")
    
    def _init_session(self) -> requests.Session:
        """初始化请求会话"""
        session = requests.Session()
        
        # 设置请求头
        if self.config.user_agent:
            session.headers.update({
                'User-Agent': self.config.user_agent
            })
        else:
            # 使用随机User-Agent
            ua = UserAgent()
            session.headers.update({
                'User-Agent': ua.random
            })
        
        # 设置超时
        session.timeout = self.config.timeout
        
        # 配置代理
        if self.config.use_proxy and self.config.proxy_url:
            session.proxies = {
                'http': self.config.proxy_url,
                'https': self.config.proxy_url
            }
        
        return session
    
    def scrape_page(self, url: str) -> Optional[Dict[str, Any]]:
        """爬取单个页面"""
        self.logger.info(f"开始爬取: {url}")
        
        # 速率限制
        self.rate_limiter.wait()
        
        try:
            # 发送请求
            response = self.session.get(url, timeout=self.config.timeout)
            response.raise_for_status()
            
            # 解析内容
            soup = BeautifulSoup(response.content, 'lxml')
            
            # 提取数据
            page_data = {
                'url': url,
                'title': self._extract_title(soup),
                'meta_description': self._extract_meta_description(soup),
                'headings': self._extract_headings(soup),
                'links': self._extract_links(soup, url),
                'text_content': self._extract_text_content(soup),
                'images': self._extract_images(soup, url),
                'timestamp': time.time()
            }
            
            self.stats['pages_scraped'] += 1
            self.logger.info(f"成功爬取: {url}")
            
            return page_data
            
        except requests.RequestException as e:
            self.stats['errors'] += 1
            self.logger.error(f"请求失败 {url}: {e}")
            return None
        except Exception as e:
            self.stats['errors'] += 1
            self.logger.error(f"爬取失败 {url}: {e}")
            return None
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """提取页面标题"""
        title_tag = soup.find('title')
        return title_tag.get_text(strip=True) if title_tag else ""
    
    def _extract_meta_description(self, soup: BeautifulSoup) -> str:
        """提取meta描述"""
        meta_tag = soup.find('meta', attrs={'name': 'description'})
        return meta_tag.get('content', '') if meta_tag else ""
    
    def _extract_headings(self, soup: BeautifulSoup) -> Dict[str, List[str]]:
        """提取标题标签"""
        headings = {}
        for i in range(1, 7):
            h_tags = soup.find_all(f'h{i}')
            if h_tags:
                headings[f'h{i}'] = [tag.get_text(strip=True) for tag in h_tags]
        return headings
    
    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> List[Dict[str, str]]:
        """提取链接"""
        links = []
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            full_url = self.url_manager.normalize_url(base_url, href)
            
            if self.url_manager.is_valid_url(full_url):
                links.append({
                    'text': a_tag.get_text(strip=True),
                    'url': full_url,
                    'title': a_tag.get('title', '')
                })
        return links
    
    def _extract_text_content(self, soup: BeautifulSoup) -> str:
        """提取文本内容"""
        # 移除script和style标签
        for script in soup(["script", "style"]):
            script.decompose()
        
        # 获取文本并清理
        text = soup.get_text()
        return self.data_processor.clean_text(text)
    
    def _extract_images(self, soup: BeautifulSoup, base_url: str) -> List[Dict[str, str]]:
        """提取图片"""
        images = []
        for img_tag in soup.find_all('img', src=True):
            src = img_tag['src']
            full_url = self.url_manager.normalize_url(base_url, src)
            
            images.append({
                'url': full_url,
                'alt': img_tag.get('alt', ''),
                'title': img_tag.get('title', '')
            })
        return images
    
    def scrape_multiple_pages(self, urls: List[str]) -> List[Dict[str, Any]]:
        """爬取多个页面"""
        results = []
        
        for i, url in enumerate(urls):
            if self.stats['pages_scraped'] >= self.config.max_pages:
                self.logger.warning("达到最大爬取页面数限制")
                break
            
            self.logger.info(f"进度: {i+1}/{len(urls)}")
            
            result = self.scrape_page(url)
            if result:
                results.append(result)
            
            # 随机延迟，避免被识别为机器人
            time.sleep(random.uniform(0.5, 1.5))
        
        return results
    
    def crawl_website(self, start_url: str, max_pages: Optional[int] = None) -> List[Dict[str, Any]]:
        """爬取整个网站"""
        self.logger.info(f"开始爬取网站: {start_url}")
        
        if max_pages:
            self.config.max_pages = max_pages
        
        # 添加起始URL
        self.url_manager.add_url(start_url)
        
        results = []
        timer = Timer().start()
        
        while True:
            # 检查是否达到限制
            if self.url_manager.get_visited_count() >= self.config.max_pages:
                self.logger.info("达到最大页面数限制")
                break
            
            # 获取下一个URL
            current_url = self.url_manager.get_next_url()
            if not current_url:
                self.logger.info("没有更多URL可爬取")
                break
            
            # 爬取页面
            page_data = self.scrape_page(current_url)
            if page_data:
                results.append(page_data)
                
                # 添加发现的链接到队列
                new_links = [link['url'] for link in page_data['links']]
                added_count = self.url_manager.add_urls(new_links)
                self.logger.info(f"发现 {added_count} 个新链接")
            
            # 显示进度
            self._print_progress(timer)
        
        timer.stop()
        self.logger.info(f"爬取完成，共爬取 {len(results)} 个页面")
        
        return results
    
    def save_data(self, data: List[Dict], base_filename: str = "scraped_data"):
        """保存爬取的数据"""
        if not data:
            self.logger.warning("没有数据需要保存")
            return
        
        self.logger.info("开始保存数据...")
        
        # 保存为JSON
        if self.config.save_format in ['json', 'both']:
            if self.storage.save_to_json(data, base_filename):
                self.logger.info(f"JSON数据已保存: {base_filename}.json")
        
        # 保存为CSV
        if self.config.save_format in ['csv', 'both']:
            # 转换数据格式以适应CSV
            csv_data = self._prepare_csv_data(data)
            if self.storage.save_to_csv(csv_data, base_filename):
                self.logger.info(f"CSV数据已保存: {base_filename}.csv")
        
        # 保存到SQLite
        if self.storage.save_to_sqlite(data, base_filename):
            self.logger.info(f"数据已保存到SQLite数据库")
    
    def _prepare_csv_data(self, data: List[Dict]) -> List[Dict]:
        """准备CSV格式的数据"""
        csv_data = []
        for item in data:
            csv_item = {
                'url': item['url'],
                'title': item['title'],
                'description': item['meta_description'],
                'text_content': item['text_content'][:500],  # 限制文本长度
                'link_count': len(item['links']),
                'image_count': len(item['images']),
                'timestamp': item['timestamp']
            }
            csv_data.append(csv_item)
        return csv_data
    
    def _print_progress(self, timer: Timer):
        """打印进度信息"""
        elapsed = timer.elapsed()
        pages = self.stats['pages_scraped']
        errors = self.stats['errors']
        queue_size = self.url_manager.get_queue_size()
        
        if pages > 0:
            avg_time = elapsed / pages
            self.logger.info(
                f"进度: {pages} 页, {errors} 错误, "
                f"队列: {queue_size}, "
                f"平均: {avg_time:.2f}s/页, "
                f"总耗时: {timer.format_elapsed()}"
            )
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            **self.stats,
            'queue_size': self.url_manager.get_queue_size(),
            'visited_count': self.url_manager.get_visited_count()
        }
    
    def close(self):
        """关闭爬虫"""
        if self.session:
            self.session.close()
        self.logger.info("WebScraper已关闭")

# 使用示例和测试代码
def demo_basic_usage():
    """基本使用演示"""
    print("=== Web Scraper Demo ===")
    
    # 创建爬虫实例
    scraper = WebScraper()
    
    # 示例URL（使用一个实际的测试网站）
    test_urls = [
        "https://httpbin.org/html",
        "https://example.com",
    ]
    
    print("爬取多个页面...")
    results = scraper.scrape_multiple_pages(test_urls)
    
    print(f"\n爬取结果:")
    print(f"成功: {len(results)} 页")
    print(f"统计: {scraper.get_stats()}")
    
    # 保存数据
    if results:
        scraper.save_data(results, "demo_results")
        print("数据已保存!")
    
    scraper.close()

def demo_crawl_website():
    """网站爬取演示"""
    print("\n=== 网站爬取演示 ===")
    
    # 创建配置
    from config import FAST_CONFIG
    
    scraper = WebScraper(FAST_CONFIG)
    
    # 注意：实际使用时请替换为允许爬取的网站
    start_url = "https://example.com"
    
    print(f"开始爬取网站: {start_url}")
    results = scraper.crawl_website(start_url, max_pages=5)
    
    print(f"\n爬取完成:")
    print(f"总共爬取: {len(results)} 页")
    print(f"统计: {scraper.get_stats()}")
    
    if results:
        scraper.save_data(results, "website_crawl")
    
    scraper.close()

if __name__ == "__main__":
    # 运行演示
    try:
        demo_basic_usage()
        demo_crawl_website()
        print("\n=== 所有演示完成 ===")
    except Exception as e:
        print(f"演示出错: {e}")
        print("这可能是因为网络问题或目标网站不可访问")