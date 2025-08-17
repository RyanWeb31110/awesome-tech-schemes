# 优秀技术方案图书馆

这是一个用于收集和整理优秀技术方案文档的仓库。通过自动化工具，可以将各大平台的技术文章爬取下来，分门别类地存储在本地。

## 项目结构

```
awesome-tech-schemes/
├── README.md                 # 项目说明
├── requirements.txt          # Python依赖
├── tech_collector.py         # 主要爬取工具
├── config.py                # 配置文件
├── categories/              # 分类存储目录
│   ├── frontend/           # 前端技术
│   ├── backend/            # 后端技术
│   ├── devops/             # 运维技术
│   ├── ai-ml/              # AI/机器学习
│   ├── architecture/       # 架构设计
│   └── others/             # 其他分类
├── docs/                   # 爬取的文档存储
│   └── [按日期和分类组织]
└── images/                 # 图片存储目录
    └── [按文章哈希组织]
```

## 功能特性

- 🕷️ 支持多平台文章爬取（微信公众号、掘金、博客园等）
- 📂 自动分类存储技术文档
- 🖼️ 自动下载并保存文章图片
- 🏷️ 基于关键词的智能分类
- 📝 保存原始链接和元数据
- 🔍 生成索引文件便于查找

## 快速开始

### 安装

```bash
# 克隆仓库
git clone <repository-url>
cd awesome-tech-schemes

# 方法一：直接安装依赖
pip3 install -r requirements.txt

# 方法二：使用安装脚本
./setup.sh

# 方法三：使用虚拟环境安装
./setup.sh --venv
```

### 使用方法

```bash
# 爬取单篇文章
python3 tech_collector.py -u "https://mp.weixin.qq.com/s/0JxKxoB7pWkPdFTcfpUbMw"

# 批量爬取
python3 tech_collector.py -f urls_example.txt

# 运行示例
python3 example_usage.py

# 查看帮助
python3 tech_collector.py --help
```

## 支持的平台

- ✅ 微信公众号文章
- 🔄 掘金（计划中）
- 🔄 知乎（计划中）
- 🔄 CSDN（计划中）
- 🔄 博客园（计划中）

## 许可证

MIT License
