"""
基本使用示例
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scraper import WebScraper
from config import ScraperConfig
from utils import Timer

def example_basic_scraping():
    """示例1: 基础爬取"""
    print("=== 示例1: 基础爬取 ===")
    
    # 创建爬虫实例
    scraper = WebScraper()
    
    # 要爬取的URL列表
    urls = [
        "https://example.com",
        "https://httpbin.org/html",
    ]
    
    print("开始爬取...")
    results = scraper.scrape_multiple_pages(urls)
    
    print(f"\n爬取完成!")
    print(f"成功爬取 {len(results)} 个页面")
    
    # 显示第一个结果的部分信息
    if results:
        first_result = results[0]
        print(f"\n第一个页面的信息:")
        print(f"标题: {first_result.get('title', 'N/A')}")
        print(f"URL: {first_result.get('url', 'N/A')}")
        print(f"链接数量: {len(first_result.get('links', []))}")
        print(f"图片数量: {len(first_result.get('images', []))}")
    
    # 保存数据
    if results:
        scraper.save_data(results, "basic_scrape_results")
        print("\n数据已保存到 data/ 目录")
    
    scraper.close()

def example_custom_config():
    """示例2: 使用自定义配置"""
    print("\n=== 示例2: 自定义配置 ===")
    
    # 创建自定义配置
    config = ScraperConfig(
        delay=2.0,              # 2秒延迟
        timeout=30,             # 30秒超时
        retry_times=3,          # 重试3次
        max_pages=10,           # 最多爬取10页
        output_dir="data",      # 输出目录
        save_format="both",     # 同时保存JSON和CSV
        log_level="DEBUG"       # DEBUG日志级别
    )
    
    # 使用配置创建爬虫
    scraper = WebScraper(config)
    
    # 爬取单个页面
    url = "https://example.com"
    print(f"使用自定义配置爬取: {url}")
    
    result = scraper.scrape_page(url)
    
    if result:
        print("\n爬取成功!")
        print(f"页面标题: {result['title']}")
        print(f"元描述: {result['meta_description']}")
        print(f"文本长度: {len(result['text_content'])} 字符")
        
        # 保存单个结果
        scraper.save_data([result], "custom_config_demo")
    
    scraper.close()

def example_data_extraction():
    """示例3: 数据提取演示"""
    print("\n=== 示例3: 数据提取演示 ===")
    
    from utils import DataProcessor
    
    # 示例文本
    sample_text = """
    联系我们: contact@example.com 或 support@demo.com
    访问我们的网站: https://www.example.com 和 http://demo.com
    电话: +1-555-123-4567 或 (555) 987-6543
    """
    
    processor = DataProcessor()
    
    print("原始文本:")
    print(sample_text)
    
    print("\n提取的邮箱:")
    emails = processor.extract_emails(sample_text)
    for email in emails:
        print(f"  - {email}")
    
    print("\n提取的URL:")
    urls = processor.extract_urls(sample_text)
    for url in urls:
        print(f"  - {url}")
    
    print("\n提取的电话号码:")
    phones = processor.extract_phone_numbers(sample_text)
    for phone in phones:
        print(f"  - {phone}")
    
    print("\n清理后的文本:")
    cleaned = processor.clean_text(sample_text)
    print(cleaned[:200] + "..." if len(cleaned) > 200 else cleaned)

def example_error_handling():
    """示例4: 错误处理演示"""
    print("\n=== 示例4: 错误处理演示 ===")
    
    scraper = WebScraper()
    
    # 测试无效URL
    invalid_url = "https://this-website-does-not-exist-12345.com"
    print(f"尝试爬取无效URL: {invalid_url}")
    
    result = scraper.scrape_page(invalid_url)
    
    if result is None:
        print("爬取失败 (这是预期的结果)")
    
    # 测试格式错误的URL
    malformed_url = "not-a-valid-url"
    print(f"\n尝试爬取格式错误的URL: {malformed_url}")
    
    result = scraper.scrape_page(malformed_url)
    
    if result is None:
        print("爬取失败 (这是预期的结果)")
    
    # 显示统计信息
    stats = scraper.get_stats()
    print(f"\n统计信息:")
    print(f"  尝试爬取: 2 页")
    print(f"  成功: {stats['pages_scraped']} 页")
    print(f"  失败: {stats['errors']} 页")
    
    scraper.close()

def example_complete_workflow():
    """示例5: 完整工作流程"""
    print("\n=== 示例5: 完整工作流程 ===")
    
    timer = Timer().start()
    
    # 步骤1: 配置爬虫
    config = ScraperConfig(
        delay=1.5,
        timeout=20,
        max_pages=5,
        save_format="both"
    )
    
    scraper = WebScraper(config)
    
    # 步骤2: 准备URL列表
    urls = [
        "https://example.com",
        "https://httpbin.org/html",
        "https://httpbin.org/links/5",
    ]
    
    print(f"步骤1-2: 配置完成，准备爬取 {len(urls)} 个页面")
    
    # 步骤3: 执行爬取
    print("\n步骤3: 开始爬取...")
    results = scraper.scrape_multiple_pages(urls)
    
    # 步骤4: 处理数据
    print("\n步骤4: 处理数据...")
    if results:
        total_links = sum(len(result.get('links', [])) for result in results)
        total_images = sum(len(result.get('images', [])) for result in results)
        
        print(f"  - 总页面数: {len(results)}")
        print(f"  - 总链接数: {total_links}")
        print(f"  - 总图片数: {total_images}")
    
    # 步骤5: 保存数据
    print("\n步骤5: 保存数据...")
    if results:
        scraper.save_data(results, "complete_workflow_results")
        print("  - 数据已保存到 data/ 目录")
    
    # 步骤6: 查看统计
    print("\n步骤6: 统计信息")
    stats = scraper.get_stats()
    timer.stop()
    
    print(f"  - 爬取耗时: {timer.format_elapsed()}")
    print(f"  - 成功页面: {stats['pages_scraped']}")
    print(f"  - 失败页面: {stats['errors']}")
    print(f"  - 成功率: {((stats['pages_scraped'] / len(urls)) * 100):.1f}%")
    
    scraper.close()
    
    print("\n=== 工作流程完成 ===")

if __name__ == "__main__":
    print("Web Scraper Demo - 使用示例")
    print("=" * 50)
    
    try:
        # 运行所有示例
        example_basic_scraping()
        example_custom_config()
        example_data_extraction()
        example_error_handling()
        example_complete_workflow()
        
        print("\n" + "=" * 50)
        print("所有示例执行完成!")
        print("请查看 data/ 目录中的输出文件")
        
    except Exception as e:
        print(f"\n示例执行出错: {e}")
        print("请确保网络连接正常，目标网站可访问")