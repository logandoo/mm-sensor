@echo off
REM Vision Skill 安装脚本 (Windows)

setlocal enabledelayedexpansion

set SKILL_NAME=mm-sensor
set SCRIPT_DIR=%~dp0

echo ===================================
echo   Vision Skill 安装脚本
echo ===================================
echo.

REM 检测 Windows 版本
echo 检测到操作系统: Windows
echo.

REM 安装位置选项
echo 请选择安装位置:
echo   1^) 全局安装 (%%USERPROFILE%%\.config\opencode\skills\^)
echo   2^) 项目安装 (.opencode\skills\^)
echo.
set /p choice="请输入选项 [1/2]: "

if "%choice%"=="1" (
    set INSTALL_DIR=%USERPROFILE%\.config\opencode\skills\%SKILL_NAME%
) else if "%choice%"=="2" (
    set INSTALL_DIR=.opencode\skills\%SKILL_NAME%
) else (
    echo 无效选项，退出安装
    pause
    exit /b 1
)

echo.
echo 安装目录: %INSTALL_DIR%
echo.

REM 检查是否已存在
if exist "%INSTALL_DIR%" (
    echo 警告: 目标目录已存在
    set /p overwrite="是否覆盖? [y/N]: "
    if /i not "!overwrite!"=="y" (
        echo 安装取消
        pause
        exit /b 0
    )
    echo 正在删除旧版本...
    rmdir /s /q "%INSTALL_DIR%"
)

REM 创建目录
echo 正在创建目录...
mkdir "%INSTALL_DIR%"

REM 复制文件
echo 正在复制文件...
copy "%SCRIPT_DIR%SKILL.md" "%INSTALL_DIR%\" >nul
copy "%SCRIPT_DIR%config.toml" "%INSTALL_DIR%\" >nul
copy "%SCRIPT_DIR%vision-spec.md" "%INSTALL_DIR%\" >nul

REM 复制 Python 脚本
if exist "%SCRIPT_DIR%vision.py" copy "%SCRIPT_DIR%vision.py" "%INSTALL_DIR%\" >nul

REM 复制安装脚本（可选）
if exist "%SCRIPT_DIR%install.sh" copy "%SCRIPT_DIR%install.sh" "%INSTALL_DIR%\" >nul
if exist "%SCRIPT_DIR%install.bat" copy "%SCRIPT_DIR%install.bat" "%INSTALL_DIR%\" >nul

echo.
echo 安装完成!
echo.
echo 已安装文件:
echo   - %INSTALL_DIR%\SKILL.md
echo   - %INSTALL_DIR%\config.toml
echo   - %INSTALL_DIR%\vision-spec.md
echo.
echo 下一步:
echo   1. 编辑 %INSTALL_DIR%\config.toml 配置视觉模型
echo   2. 重启 opencode 使配置生效
echo.
echo ===================================
pause
