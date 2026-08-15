#!/bin/bash
# Vision Skill 安装脚本 (Linux/macOS)

set -e

SKILL_NAME="mm-sensor"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "==================================="
echo "  Vision Skill 安装脚本"
echo "==================================="
echo ""

# 检测操作系统
OS="$(uname -s)"
case "$OS" in
    Linux*)     PLATFORM="linux";;
    Darwin*)    PLATFORM="macos";;
    *)          PLATFORM="unknown";;
esac

echo "检测到操作系统: $PLATFORM"
echo ""

# 安装位置选项
echo "请选择安装位置:"
echo "  1) 全局安装 (~/.config/opencode/skills/)"
echo "  2) 项目安装 (.opencode/skills/)"
echo ""
read -p "请输入选项 [1/2]: " choice

case "$choice" in
    1)
        INSTALL_DIR="$HOME/.config/opencode/skills/$SKILL_NAME"
        ;;
    2)
        INSTALL_DIR=".opencode/skills/$SKILL_NAME"
        ;;
    *)
        echo -e "${RED}无效选项，退出安装${NC}"
        exit 1
        ;;
esac

echo ""
echo "安装目录: $INSTALL_DIR"
echo ""

# 检查是否已存在
if [ -d "$INSTALL_DIR" ]; then
    echo -e "${YELLOW}警告: 目标目录已存在${NC}"
    read -p "是否覆盖? [y/N]: " overwrite
    case "$overwrite" in
        [yY]|[yY][eE][sS])
            echo "正在删除旧版本..."
            rm -rf "$INSTALL_DIR"
            ;;
        *)
            echo "安装取消"
            exit 0
            ;;
    esac
fi

# 创建目录
echo "正在创建目录..."
mkdir -p "$INSTALL_DIR"

# 复制文件
echo "正在复制文件..."
cp "$SCRIPT_DIR/SKILL.md" "$INSTALL_DIR/"
cp "$SCRIPT_DIR/config.toml" "$INSTALL_DIR/"
cp "$SCRIPT_DIR/vision-spec.md" "$INSTALL_DIR/"

# 复制 Python 脚本
if [ -f "$SCRIPT_DIR/vision.py" ]; then
    cp "$SCRIPT_DIR/vision.py" "$INSTALL_DIR/"
    chmod +x "$INSTALL_DIR/vision.py"
fi

# 复制安装脚本（可选）
if [ -f "$SCRIPT_DIR/install.sh" ]; then
    cp "$SCRIPT_DIR/install.sh" "$INSTALL_DIR/"
fi
if [ -f "$SCRIPT_DIR/install.bat" ]; then
    cp "$SCRIPT_DIR/install.bat" "$INSTALL_DIR/"
fi

echo ""
echo -e "${GREEN}安装完成!${NC}"
echo ""
echo "已安装文件:"
echo "  - $INSTALL_DIR/SKILL.md"
echo "  - $INSTALL_DIR/config.toml"
echo "  - $INSTALL_DIR/vision-spec.md"
echo ""
echo "下一步:"
echo "  1. 编辑 $INSTALL_DIR/config.toml 配置视觉模型"
echo "  2. 重启 opencode 使配置生效"
echo ""
echo "==================================="
