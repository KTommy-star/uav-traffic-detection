@echo off
chcp 65001 >nul 2>&1
setlocal enabledelayedexpansion

:: 设置 Python 输出编码为 UTF-8
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1

echo =========================================
echo   无人机车流检测系统 v2.0
echo =========================================
echo.

:: ---- 找 Python（Windows 优先顺序：py → python → python3） ----
set PY=
for %%p in (py python python3) do (
    where %%p >nul 2>&1
    if not errorlevel 1 (
        set PY=%%p
        goto :found
    )
)
echo [ERROR] 未找到 Python，请先安装 Python 3.9+
echo         https://www.python.org/downloads/
echo         安装时请勾选 "Add Python to PATH"
echo.
pause
exit /b 1

:found
echo [OK] 找到 Python:
%PY% --version
echo.

:: ---- 检查 Python 版本 ----
for /f "tokens=2 delims=. " %%v in ('%PY% --version 2^>^&1') do set PY_MAJOR=%%v
if %PY_MAJOR% LSS 3 (
    echo [ERROR] 需要 Python 3.9+，当前版本过低
    pause
    exit /b 1
)

:: ---- 切换到脚本所在目录 ----
cd /d "%~dp0"

:: ---- 创建 venv + 安装依赖 ----
if not exist ".venv\Scripts\python.exe" (
    echo [1/2] 创建虚拟环境并安装依赖（首次运行约 3-5 分钟）...
    echo.
    %PY% -m venv .venv
    if errorlevel 1 (
        echo [ERROR] 创建虚拟环境失败
        pause
        exit /b 1
    )
    echo [OK] 虚拟环境已创建
    echo.
    echo [2/2] 安装依赖包...
    .venv\Scripts\python.exe -m pip install --upgrade pip --quiet
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] 依赖安装失败，请检查网络连接后重试
        pause
        exit /b 1
    )
    echo [OK] 依赖安装完成
    echo.
)

:: ---- 确保必要目录存在 ----
if not exist "data\videos" mkdir data\videos
if not exist "data\demo"   mkdir data\demo
if not exist "outputs"     mkdir outputs

:: ---- 检查是否有测试视频 ----
set HAS_VIDEO=0
for %%f in ("data\demo\*.mp4" "data\videos\*.mp4" "可测试用的车流视频\*.mp4") do (
    if exist %%f set HAS_VIDEO=1
)
if %HAS_VIDEO%==0 (
    echo [提示] 未找到测试视频，请通过 Dashboard 上传
    echo.
)

:: ---- 启动 ----
echo =========================================
echo   服务启动中: http://localhost:8080
echo   按 Ctrl+C 停止
echo =========================================
echo.

.venv\Scripts\python.exe start.py
if errorlevel 1 (
    echo.
    echo [ERROR] 服务异常退出
)
pause
