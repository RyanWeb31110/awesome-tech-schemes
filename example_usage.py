#!/usr/bin/env python3
"""
示例使用脚本
演示如何使用技术文档收集工具
"""

from tech_collector import TechCollector

def main():
    # 创建收集器实例
    collector = TechCollector()
    
    # 示例URL（你提供的微信文章）
    example_url = "https://mp.weixin.qq.com/s/0JxKxoB7pWkPdFTcfpUbMw"
    
    print("=== 技术文档收集器示例 ===")
    print(f"正在收集文章: {example_url}")
    
    # 收集文章
    success = collector.collect_article(example_url)
    
    if success:
        print("✅ 文章收集成功！")
        print("\n📁 你可以在以下位置查看收集的文档：")
        print("- docs/ 目录下按日期和分类组织的文档")
        print("- categories/ 目录下的分类索引文件")
    else:
        print("❌ 文章收集失败，请检查URL或网络连接")

if __name__ == "__main__":
    main()
