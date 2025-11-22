"""
示例2: 网站爬虫示例
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scraper import WebScraper
from config import ScraperConfig, POLITE_CONFIG
from utils import URLManager

def example_website_crawler():
    """网站爬取示例"""
    print("=== 网站爬取示例 ===")
    
    # 使用礼貌配置
    scraper = WebScraper(POLITE_CONFIG)
    
    # 起始URL（请替换为允许爬取的网站）
    start_url = "https://example.com"
    
    print(f"开始爬取网站: {start_url}")
    print(f"配置: 延迟={POLITE_CONFIG.delay}秒, 最大页面={POLITE_CONFIG.max_pages}")
    
    # 爬取网站
    results = scraper.crawl_website(start_url, max_pages=3)
    
    print(f"\n爬取完成!")
    print(f"总共爬取: {len(results)} 个页面")
    
    # 显示爬取的页面信息
    if results:
        print("\n爬取的页面:")
        for i, result in enumerate(results, 1):
            print(f"  {i}. {result['title']}")
            print(f"     URL: {result['url']}")
            print(f"     链接: {len(result['links'])} 个")
    
    # 保存结果
    if results:
        scraper.save_data(results, "website_crawl_results")
        print("\n结果已保存!")
    
    scraper.close()

def example_sitemap_crawler():
    """基于sitemap的爬取示例"""
    print("\n=== Sitemap爬取示例 ===")
    
    # 创建爬虫
    config = ScraperConfig(
        delay=2.0,
        max_pages=10,
        timeout=30
    )
    scraper = WebScraper(config)
    
    # 示例URL列表（模拟sitemap）
    sitemap_urls = [
        "https://example.com",
        "https://httpbin.org/html",
        "https://httpbin.org/links/10",
    ]
    
    print(f"从sitemap爬取 {len(sitemap_urls)} 个页面")
    
    # 爬取页面
    results = scraper.scrape_multiple_pages(sitemap_urls)
    
    print(f"\n爬取完成!")
    print(f"成功: {len(results)} 页")
    
    # 分析结果
    if results:
        all_links = []
        for result in results:
            all_links.extend([link['url'] for link in result['links']])
        
        print(f"发现的总链接数: {len(all_links)}")
        print(f"唯一链接数: {len(set(all_links))}")
    
    # 保存结果
    if results:
        scraper.save_data(results, "sitemap_crawl_results")
    
    scraper.close()

def example_focused_crawler():
    """主题聚焦爬虫示例"""
    print("\n=== 主题聚焦爬虫示例 ===")
    
    class FocusedWebScraper(WebScraper):
        """主题聚焦爬虫"""
        
        def __init__(self, config=None, keywords=None):
            super().__init__(config)
            self.keywords = keywords or []
            self.relevant_pages = []
        
        def is_relevant(self, page_data):
            """检查页面是否与主题相关"""
            if not self.keywords:
                return True
            
            text_content = page_data.get('text_content', '').lower()
            title = page_data.get('title', '').lower()
            
            # 检查关键词
            for keyword in self.keywords:
                if keyword.lower() in text_content or keyword.lower() in title:
                    return True
            
            return False
        
        def scrape_page(self, url):
            """重写爬取方法，添加相关性检查"""
            result = super().scrape_page(url)
            
            if result and self.is_relevant(result):
                self.relevant_pages.append(result)
                self.logger.info(f"找到相关页面: {url}")
            
            return result
    
    # 创建聚焦爬虫
    config = ScraperConfig(max_pages=5)
    keywords = ["example", "demo", "test"]
    
    scraper = FocusedWebScraper(config, keywords)
    
    print(f"主题关键词: {keywords}")
    
    # 测试URL
    urls = [
        "https://example.com",
        "https://httpbin.org/html",
    ]
    
    print(f"\n开始爬取 {len(urls)} 个页面...")
    scraper.scrape_multiple_pages(urls)
    
    print(f"\n找到 {len(scraper.relevant_pages)} 个相关页面")
    
    # 显示相关页面
    if scraper.relevant_pages:
        print("\n相关页面:")
        for i, page in enumerate(scraper.relevant_pages, 1):
            print(f"  {i}. {page['title']}")
            print(f"     URL: {page['url']}")
    
    # 保存相关页面
    if scraper.relevant_pages:
        scraper.save_data(scraper.relevant_pages, "focused_crawl_results")
    
    scraper.close()

def example_crawl_with_depth_limit():
    """深度限制爬取示例"""
    print("\n=== 深度限制爬取示例 ===")
    
    class DepthLimitedScraper(WebScraper):
        """深度限制爬虫"""
        
        def __init__(self, config=None, max_depth=2):
            super().__init__(config)
            self.max_depth = max_depth
            self.url_depths = {}
        
        def crawl_website(self, start_url, max_pages=None):
            """重写爬取方法，添加深度限制"""
            self.logger.info(f"开始深度限制爬取 (最大深度: {self.max_depth})")
            
            # 设置起始URL深度
            self.url_depths[start_url] = 0
            self.url_manager.add_url(start_url)
            
            results = []
            
            while True:
                if self.url_manager.get_visited_count() >= self.config.max_pages:
                    break
                
                current_url = self.url_manager.get_next_url()
                if not current_url:
                    break
                
                # 检查深度
                current_depth = self.url_depths.get(current_url, 0)
                if current_depth > self.max_depth:
                    continue
                
                # 爬取页面
                page_data = self.scrape_page(current_url)
                if page_data:
                    results.append(page_data)
                    
                    # 添加新链接并记录深度
                    new_depth = current_depth + 1
                    for link in page_data['links']:
                        link_url = link['url']
                        if link_url not in self.url_depths:
                            self.url_depths[link_url] = new_depth
                            self.url_manager.add_url(link_url)
            
            return results
    
    # 创建深度限制爬虫
    config = ScraperConfig(max_pages=10)
    scraper = DepthLimitedScraper(config, max_depth=2)
    
    print(f"最大爬取深度: 2")
    print(f"最大页面数: 10")
    
    # 开始爬取
    start_url = "https://example.com"
    print(f"\n从 {start_url} 开始爬取")
    
    results = scraper.crawl_website(start_url)
    
    print(f"\n爬取完成!")
    print(f"总共爬取: {len(results)} 个页面")
    
    # 显示各深度页面数
    depth_counts = {}
    for url, depth in scraper.url_depths.items():
        depth_counts[depth] = depth_counts.get(depth, 0) + 1
    
    print("\n各深度页面数:")
    for depth in sorted(depth_counts.keys()):
        print(f"  深度 {depth}: {depth_counts[depth]} 页")
    
    scraper.close()

if __name__ == "__main__":
    print("Web Scraper 高级示例")
    print("=" * 60)
    
    try:
        # 运行示例
        example_website_crawler()
        example_sitemap_crawler()
        example_focused_crawler()
        example_crawl_with_depth_limit()
        
        print("\n" + "=" * 60)
        print("所有高级示例执行完成!")
        
    except Exception as e:
        print(f"\n示例执行出错: {e}")
        print("请确保网络连接正常")