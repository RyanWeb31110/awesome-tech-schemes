#!/usr/bin/env python3
"""
技术方案文档收集工具
支持从各大平台爬取技术文章并分类存储
"""

import os
import re
import sys
import time
import json
import hashlib
import argparse
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse, unquote, urljoin
from typing import Dict, List, Optional, Tuple
import uuid

import requests
import jieba
from bs4 import BeautifulSoup
from markdownify import markdownify as md
from fake_useragent import UserAgent
import click
from tqdm import tqdm
import yaml

from config import (
    CATEGORIES_DIR, DOCS_DIR, CATEGORY_KEYWORDS, USER_AGENTS,
    REQUEST_TIMEOUT, RETRY_TIMES, RETRY_DELAY, MAX_FILENAME_LENGTH
)

# 图片存储目录
IMAGES_DIR = Path(__file__).parent / "images"


class ArticleScraper:
    """文章爬取器基类"""
    
    def __init__(self):
        self.session = requests.Session()
        self.ua = UserAgent()
        self.setup_session()
        
    def setup_session(self):
        """设置会话"""
        headers = {
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        self.session.headers.update(headers)
        
    def get_page_content(self, url: str) -> Optional[str]:
        """获取页面内容"""
        for attempt in range(RETRY_TIMES):
            try:
                # 更新headers模拟真实浏览器
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
                    'Accept-Encoding': 'gzip, deflate, br',
                    'Referer': 'https://mp.weixin.qq.com/',
                    'Connection': 'keep-alive',
                    'Upgrade-Insecure-Requests': '1',
                    'Sec-Fetch-Dest': 'document',
                    'Sec-Fetch-Mode': 'navigate',
                    'Sec-Fetch-Site': 'same-origin',
                    'Cache-Control': 'max-age=0'
                }
                
                self.session.headers.update(headers)
                response = self.session.get(url, timeout=REQUEST_TIMEOUT)
                response.raise_for_status()
                response.encoding = response.apparent_encoding
                
                # 检查是否遇到验证页面
                if "环境异常" in response.text or "验证" in response.text:
                    print(f"遇到验证页面，可能需要手动获取内容")
                    return None
                
                return response.text
            except Exception as e:
                print(f"尝试 {attempt + 1} 失败: {e}")
                if attempt < RETRY_TIMES - 1:
                    time.sleep(RETRY_DELAY)
                else:
                    print(f"无法获取页面内容: {url}")
                    return None
        return None
    

    
    def extract_article_info(self, url: str, content: str) -> Optional[Dict]:
        """提取文章信息，子类需要实现"""
        raise NotImplementedError
    
    def download_image(self, image_url: str, save_dir: Path) -> Optional[str]:
        """下载图片并返回本地路径"""
        try:
            # 清理URL
            if image_url.startswith('//'):
                image_url = 'https:' + image_url
            elif not image_url.startswith('http'):
                return None
                
            # 解码HTML实体
            image_url = image_url.replace('&amp;', '&')
            
            print(f"正在下载图片: {image_url}")
            
            # 获取图片
            response = self.session.get(image_url, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            
            # 生成文件名
            parsed_url = urlparse(image_url)
            file_extension = parsed_url.path.split('.')[-1].lower()
            if file_extension not in ['jpg', 'jpeg', 'png', 'gif', 'webp']:
                # 尝试从Content-Type获取
                content_type = response.headers.get('content-type', '')
                if 'jpeg' in content_type:
                    file_extension = 'jpg'
                elif 'png' in content_type:
                    file_extension = 'png'
                elif 'gif' in content_type:
                    file_extension = 'gif'
                else:
                    file_extension = 'jpg'  # 默认
            
            # 生成唯一文件名
            image_id = str(uuid.uuid4())[:8]
            filename = f"image_{image_id}.{file_extension}"
            filepath = save_dir / filename
            
            # 确保目录存在
            save_dir.mkdir(parents=True, exist_ok=True)
            
            # 保存图片
            with open(filepath, 'wb') as f:
                f.write(response.content)
                
            print(f"图片已保存: {filepath}")
            # 返回绝对路径，稍后会在处理时转换为相对路径
            return str(filepath)
            
        except Exception as e:
            print(f"下载图片失败 {image_url}: {e}")
            return None


class WeixinScraper(ArticleScraper):
    """微信公众号文章爬取器"""
    
    def extract_article_info(self, url: str, content: str) -> Optional[Dict]:
        """提取微信文章信息"""
        soup = BeautifulSoup(content, 'html.parser')
        
        # 打印部分页面内容用于调试
        print("页面标题:", soup.title.get_text() if soup.title else "无标题")
        
        # 检查是否是验证页面
        if "环境异常" in content or "完成验证后即可继续访问" in content:
            print("检测到验证页面，无法提取内容")
            return None
        
        # 提取标题 - 尝试多种选择器
        title = "未知标题"
        title_selectors = [
            'h1.rich_media_title',
            'h2.rich_media_title', 
            '.rich_media_title',
            'h1',
            'h2',
            '[data-brushtype="text"]'
        ]
        
        for selector in title_selectors:
            title_elem = soup.select_one(selector)
            if title_elem:
                title = title_elem.get_text().strip()
                break
        
        # 提取作者
        author = "未知作者"
        author_selectors = [
            'a.rich_media_meta_link',
            'span.rich_media_meta_text',
            '.rich_media_meta_link',
            '.rich_media_meta_text',
            '.profile_nickname'
        ]
        
        for selector in author_selectors:
            author_elem = soup.select_one(selector)
            if author_elem:
                author = author_elem.get_text().strip()
                break
        
        # 提取发布时间
        publish_time = ""
        time_selectors = [
            'em#publish_time',
            '#publish_time',
            '.rich_media_meta_text',
            '[data-ct]'
        ]
        
        for selector in time_selectors:
            time_elem = soup.select_one(selector)
            if time_elem:
                publish_time = time_elem.get_text().strip()
                break
        
        # 提取正文内容 - 尝试多种选择器
        content_elem = None
        content_selectors = [
            'div.rich_media_content',
            'div#js_content',
            '.rich_media_content',
            '#js_content',
            '.rich_media_area_primary',
            'div[data-role="outer"]'
        ]
        
        for selector in content_selectors:
            content_elem = soup.select_one(selector)
            if content_elem:
                break
        
        if not content_elem:
            # 如果还是找不到，尝试从整个body提取
            content_elem = soup.find('body')
            if not content_elem:
                print("未找到文章内容")
                print("页面结构:", str(soup)[:500] + "...")
                return None
            
        # 清理内容
        self._clean_content(content_elem)
        
        # 检查内容是否为空
        text_content = content_elem.get_text().strip()
        if len(text_content) < 50:  # 内容太短，可能不是正文
            print(f"提取的内容太短({len(text_content)}字符)，可能不是正文")
            print("内容预览:", text_content[:200])
            return None
        
        # 处理图片（暂时不计算相对路径，稍后在保存时处理）
        image_mapping = self._process_images(content_elem, url)
        
        # 转换为markdown
        article_content = md(str(content_elem), heading_style="ATX")
        
        print(f"成功提取文章: {title[:50]}...")
        print(f"内容长度: {len(article_content)}字符")
        
        return {
            'title': title,
            'author': author,
            'publish_time': publish_time,
            'url': url,
            'content': article_content,
            'platform': '微信公众号',
            'images': image_mapping
        }
    
    def _clean_content(self, content_elem):
        """清理内容元素"""
        # 移除脚本和样式
        for script in content_elem(["script", "style"]):
            script.decompose()
            
        # 移除广告和无关元素
        ad_classes = [
            'js_sponsor_ad_area', 'rich_media_tool', 'rich_media_extra',
            'qr_code_pc', 'code-snippet__fix', 'weapp_text_area'
        ]
        
        for class_name in ad_classes:
            for elem in content_elem.find_all(class_=class_name):
                elem.decompose()
    
    def _process_images(self, content_elem, article_url: str) -> Dict[str, str]:
        """处理文章中的图片，下载并替换链接"""
        image_mapping = {}
        
        # 创建图片保存目录
        article_hash = hashlib.md5(article_url.encode()).hexdigest()[:8]
        image_save_dir = IMAGES_DIR / article_hash
        
        # 查找所有图片元素
        img_elements = content_elem.find_all('img')
        
        print(f"找到 {len(img_elements)} 张图片")
        
        for i, img_elem in enumerate(img_elements):
            # 尝试获取图片URL
            img_src = img_elem.get('data-src') or img_elem.get('src')
            
            if not img_src or img_src in ['', 'data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7']:
                continue
                
            # 下载图片
            local_path = self.download_image(img_src, image_save_dir)
            
            if local_path:
                # 暂时使用绝对路径，稍后在保存文档时会转换为相对路径
                img_elem['src'] = local_path
                # 移除data-src属性
                if img_elem.get('data-src'):
                    del img_elem['data-src']
                    
                # 记录映射关系
                image_mapping[img_src] = local_path
                
                print(f"图片 {i+1} 已处理: {local_path}")
            else:
                print(f"图片 {i+1} 下载失败: {img_src}")
                
        return image_mapping
    



class TechCollector:
    """技术文档收集器"""
    
    def __init__(self):
        self.scrapers = {
            'mp.weixin.qq.com': WeixinScraper(),
        }
        self.ensure_directories()
        
    def ensure_directories(self):
        """确保目录结构存在"""
        DOCS_DIR.mkdir(exist_ok=True)
        CATEGORIES_DIR.mkdir(exist_ok=True)
        IMAGES_DIR.mkdir(exist_ok=True)
        
        for category in CATEGORY_KEYWORDS.keys():
            (CATEGORIES_DIR / category).mkdir(exist_ok=True)
            
    def get_scraper(self, url: str) -> Optional[ArticleScraper]:
        """根据URL获取对应的爬取器"""
        domain = urlparse(url).netloc
        return self.scrapers.get(domain)
    
    def categorize_article(self, title: str, content: str) -> str:
        """根据标题和内容对文章进行分类"""
        text = f"{title} {content}".lower()
        
        # 使用jieba分词
        words = list(jieba.cut(text))
        word_text = " ".join(words)
        
        category_scores = {}
        
        for category, keywords in CATEGORY_KEYWORDS.items():
            if category == "others":
                continue
                
            score = 0
            for keyword in keywords:
                if keyword.lower() in word_text:
                    score += 1
                    
            if score > 0:
                category_scores[category] = score
                
        if category_scores:
            return max(category_scores, key=category_scores.get)
        else:
            return "others"
    
    def generate_filename(self, title: str, url: str) -> str:
        """生成文件名"""
        # 清理标题
        clean_title = re.sub(r'[^\w\s-]', '', title).strip()
        clean_title = re.sub(r'[-\s]+', '-', clean_title)
        
        # 限制长度
        if len(clean_title) > MAX_FILENAME_LENGTH:
            clean_title = clean_title[:MAX_FILENAME_LENGTH]
            
        # 添加URL哈希避免重名
        url_hash = hashlib.md5(url.encode()).hexdigest()[:8]
        
        return f"{clean_title}-{url_hash}.md"
    
    def save_article(self, article_info: Dict, category: str) -> str:
        """保存文章"""
        filename = self.generate_filename(article_info['title'], article_info['url'])
        
        # 创建日期目录
        today = datetime.now().strftime('%Y-%m')
        save_dir = DOCS_DIR / today / category
        save_dir.mkdir(parents=True, exist_ok=True)
        
        filepath = save_dir / filename
        
        # 修正图片路径为相对于文档的路径
        if 'content' in article_info:
            article_info['content'] = self._fix_image_paths(article_info['content'], filepath)
        
        # 生成文档内容
        doc_content = self._generate_doc_content(article_info)
        
        # 保存文件
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(doc_content)
            
        # 更新分类索引
        self._update_category_index(category, article_info, filepath)
        
        return str(filepath)
    
    def _generate_doc_content(self, article_info: Dict) -> str:
        """生成文档内容"""
        content = f"""# {article_info['title']}

## 文章信息

- **作者**: {article_info['author']}
- **平台**: {article_info['platform']}
- **发布时间**: {article_info['publish_time']}
- **原文链接**: [{article_info['url']}]({article_info['url']})
- **收录时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 正文内容

{article_info['content']}

---

*本文档通过技术方案收集工具自动生成*
"""
        return content
    
    def _update_category_index(self, category: str, article_info: Dict, filepath: Path):
        """更新分类索引"""
        index_file = CATEGORIES_DIR / category / "index.yml"
        
        # 读取现有索引
        if index_file.exists():
            with open(index_file, 'r', encoding='utf-8') as f:
                index_data = yaml.safe_load(f) or {'articles': []}
        else:
            index_data = {'articles': []}
            
        # 添加新文章
        article_entry = {
            'title': article_info['title'],
            'author': article_info['author'],
            'platform': article_info['platform'],
            'publish_time': article_info['publish_time'],
            'url': article_info['url'],
            'local_path': str(filepath.relative_to(CATEGORIES_DIR.parent)),
            'collected_time': datetime.now().isoformat(),
            'images_count': len(article_info.get('images', {}))
        }
        
        index_data['articles'].append(article_entry)
        
        # 保存索引
        with open(index_file, 'w', encoding='utf-8') as f:
            yaml.dump(index_data, f, allow_unicode=True, indent=2)
    
    def _fix_image_paths(self, content: str, doc_filepath: Path) -> str:
        """修正Markdown内容中的图片路径为相对于文档的路径"""
        import re
        
        # 查找所有的图片引用
        img_pattern = r'!\[([^\]]*)\]\(([^)]+)\)'
        
        def replace_path(match):
            alt_text = match.group(1)
            img_path = match.group(2)
            
            # 如果是绝对路径且在项目内，转换为相对路径
            if img_path.startswith('/'):
                img_abs_path = Path(img_path)
                if img_abs_path.exists():
                    # 计算相对于文档的相对路径
                    try:
                        relative_path = os.path.relpath(img_abs_path, doc_filepath.parent)
                        return f'![{alt_text}]({relative_path})'
                    except ValueError:
                        # 如果无法计算相对路径，保持原样
                        pass
            
            return match.group(0)  # 保持原样
        
        return re.sub(img_pattern, replace_path, content)
    
    def collect_article(self, url: str) -> bool:
        """收集单篇文章"""
        print(f"正在处理: {url}")
        
        # 获取爬取器
        scraper = self.get_scraper(url)
        if not scraper:
            print(f"不支持的平台: {urlparse(url).netloc}")
            return False
            
        # 获取页面内容
        content = scraper.get_page_content(url)
        if not content:
            return False
            
        # 提取文章信息
        article_info = scraper.extract_article_info(url, content)
        if not article_info:
            return False
            
        # 分类文章
        category = self.categorize_article(article_info['title'], article_info['content'])
        print(f"文章分类: {category}")
        
        # 保存文章
        filepath = self.save_article(article_info, category)
        print(f"文章已保存: {filepath}")
        
        return True
    
    def collect_from_file(self, filepath: str):
        """从文件批量收集文章"""
        with open(filepath, 'r', encoding='utf-8') as f:
            urls = [line.strip() for line in f if line.strip()]
            
        print(f"开始批量收集 {len(urls)} 篇文章...")
        
        success_count = 0
        for url in tqdm(urls, desc="收集进度"):
            if self.collect_article(url):
                success_count += 1
            time.sleep(1)  # 防止请求过快
            
        print(f"收集完成: {success_count}/{len(urls)} 篇文章成功收集")


@click.command()
@click.option('--url', '-u', help='要收集的文章URL')
@click.option('--file', '-f', help='包含URL列表的文件路径')
@click.option('--category', '-c', help='手动指定分类')
@click.version_option(version='1.0.0')
def main(url, file, category):
    """技术方案文档收集工具
    
    示例:
        python tech_collector.py -u "https://mp.weixin.qq.com/s/xxxxx"
        python tech_collector.py -f urls.txt
    """
    collector = TechCollector()
    
    if url:
        collector.collect_article(url)
    elif file:
        collector.collect_from_file(file)
    else:
        click.echo("请指定要收集的URL或文件路径")
        click.echo("使用 --help 查看更多选项")


if __name__ == "__main__":
    main()
