#!/usr/bin/env python3
"""
测试相对路径功能
"""

from tech_collector import TechCollector, WeixinScraper
import requests

def main():
    print("=== 测试相对路径功能 ===")
    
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
            print(f"图片数量: {len(article_info.get('images', {}))}")
            
            if article_info.get('images'):
                print("\n📸 图片路径映射:")
                for original_url, local_path in article_info['images'].items():
                    print(f"  原始: {original_url[:60]}...")
                    print(f"  本地: {local_path}")
                    print()
            
            # 保存文章并查看路径格式
            collector = TechCollector()
            category = collector.categorize_article(article_info['title'], article_info['content'])
            filepath = collector.save_article(article_info, category)
            print(f"📁 文章已保存: {filepath}")
            
            # 检查生成的markdown中的图片路径
            print("\n🔍 检查Markdown中的图片路径:")
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = content.split('\n')
                for i, line in enumerate(lines):
                    if '![' in line and 'images/' in line:
                        print(f"  第{i+1}行: {line.strip()}")
            
        else:
            print("❌ 解析失败")
    else:
        print(f"❌ 获取页面失败: {response.status_code}")

if __name__ == "__main__":
    main()
