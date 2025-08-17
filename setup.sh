#!/bin/bash

echo "🚀 设置技术方案文档收集工具..."

# 检查Python版本
python_version=$(python3 --version 2>&1 | awk '{print $2}' | cut -d. -f1,2)
required_version="3.7"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" = "$required_version" ]; then
    echo "✅ Python版本检查通过: $python_version"
else
    echo "❌ 需要Python 3.7或更高版本，当前版本: $python_version"
    exit 1
fi

# 创建虚拟环境（可选）
if [ "$1" = "--venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
    source venv/bin/activate
    echo "✅ 虚拟环境已激活"
fi

# 安装依赖
echo "📥 安装Python依赖..."
pip3 install -r requirements.txt

# 设置权限
chmod +x tech_collector.py
chmod +x example_usage.py

echo "🎉 安装完成！"
echo ""
echo "📖 使用方法："
echo "  单篇文章: python3 tech_collector.py -u 'https://mp.weixin.qq.com/s/xxxxx'"
echo "  批量收集: python3 tech_collector.py -f urls_example.txt"
echo "  运行示例: python3 example_usage.py"
echo ""
echo "📁 文档将保存在 docs/ 目录中，分类索引在 categories/ 目录中"
