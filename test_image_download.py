#!/usr/bin/env python3
"""
测试图片下载功能
"""

from tech_collector import TechCollector, WeixinScraper
import requests

def main():
    print("=== 测试图片下载功能 ===")
    
    # 重新获取页面内容
    url = "https://mp.weixin.qq.com/s/0JxKxoB7pWkPdFTcfpUbMw"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    print("正在获取页面内容...")
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        content = response.text
        
        # 创建微信爬取器
        scraper = WeixinScraper()
        
        # 解析文章（包含图片处理）
        article_info = scraper.extract_article_info(url, content)
        
        if article_info:
            print("✅ 成功解析文章！")
            print(f"标题: {article_info['title']}")
            print(f"作者: {article_info['author']}")
            print(f"图片数量: {len(article_info.get('images', {}))}")
            
            if article_info.get('images'):
                print("\n📸 图片映射:")
                for original_url, local_path in article_info['images'].items():
                    print(f"  {original_url[:60]}... -> {local_path}")
            
            # 保存文章
            collector = TechCollector()
            category = collector.categorize_article(article_info['title'], article_info['content'])
            print(f"\n🏷️  分类: {category}")
            
            filepath = collector.save_article(article_info, category)
            print(f"📁 文章已保存: {filepath}")
            
        else:
            print("❌ 解析失败")
    else:
        print(f"❌ 获取页面失败: {response.status_code}")

if __name__ == "__main__":
    main()
