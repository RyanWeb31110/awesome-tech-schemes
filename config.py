"""
配置文件
"""
import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent

# 分类目录
CATEGORIES_DIR = PROJECT_ROOT / "categories"
DOCS_DIR = PROJECT_ROOT / "docs"

# 分类映射
CATEGORY_KEYWORDS = {
    "frontend": [
        "前端", "vue", "react", "angular", "javascript", "typescript", "css", "html",
        "webpack", "vite", "前端框架", "ui", "组件", "dom", "浏览器", "移动端",
        "小程序", "flutter", "react native", "electron"
    ],
    "backend": [
        "后端", "java", "python", "golang", "nodejs", "php", "rust", "spring",
        "django", "flask", "express", "gin", "api", "restful", "graphql",
        "数据库", "mysql", "redis", "mongodb", "postgresql", "elasticsearch"
    ],
    "devops": [
        "运维", "devops", "docker", "kubernetes", "k8s", "jenkins", "ci/cd",
        "ansible", "terraform", "监控", "nginx", "apache", "linux", "shell",
        "prometheus", "grafana", "elk", "日志", "部署", "自动化"
    ],
    "ai-ml": [
        "人工智能", "机器学习", "深度学习", "ai", "ml", "dl", "tensorflow",
        "pytorch", "神经网络", "nlp", "cv", "计算机视觉", "自然语言处理",
        "算法", "数据科学", "pandas", "numpy", "scikit-learn", "chatgpt", "llm"
    ],
    "architecture": [
        "架构", "设计模式", "微服务", "分布式", "高并发", "高可用", "性能优化",
        "系统设计", "架构设计", "服务治理", "负载均衡", "缓存", "消息队列",
        "中间件", "网关", "配置中心", "服务发现", "熔断", "限流"
    ],
    "others": []  # 默认分类
}

# 用户代理
USER_AGENTS = [
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
]

# 请求配置
REQUEST_TIMEOUT = 30
RETRY_TIMES = 3
RETRY_DELAY = 2

# 文件配置
MAX_FILENAME_LENGTH = 100
SUPPORTED_PLATFORMS = [
    "mp.weixin.qq.com",
    "juejin.cn", 
    "zhihu.com",
    "blog.csdn.net",
    "cnblogs.com"
]
