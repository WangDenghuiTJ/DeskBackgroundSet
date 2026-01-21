@echo off
chcp 65001 >nul
echo ================================================
echo    设置 Himawari 锁屏壁纸 v2（管理员权限）
echo ================================================
echo.

set "IMG_PATH=C:\Users\dell\AppData\Local\himawaripy\lockscreen.jpg"

:: 检查图片是否存在
if not exist "%IMG_PATH%" (
    echo 错误: 锁屏图片不存在！
    echo 请先运行 himawari_wallpaper.py 下载图片
    pause
    exit /b 1
)

echo 正在设置锁屏壁纸...
echo.

:: 方法1: 通过组策略注册表设置
reg add "HKLM\SOFTWARE\Policies\Microsoft\Windows\Personalization" /v LockScreenImage /t REG_SZ /d "%IMG_PATH%" /f >nul 2>&1
reg add "HKLM\SOFTWARE\Policies\Microsoft\Windows\Personalization" /v NoChangingLockScreen /t REG_DWORD /d 1 /f >nul 2>&1

:: 方法2: 通过 PersonalizationCSP 设置（Windows 10/11 推荐）
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\PersonalizationCSP" /v LockScreenImagePath /t REG_SZ /d "%IMG_PATH%" /f >nul 2>&1
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\PersonalizationCSP" /v LockScreenImageUrl /t REG_SZ /d "%IMG_PATH%" /f >nul 2>&1
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\PersonalizationCSP" /v LockScreenImageStatus /t REG_DWORD /d 1 /f >nul 2>&1

:: 方法3: 禁用 Windows 聚焦（Spotlight）
reg add "HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager" /v RotatingLockScreenEnabled /t REG_DWORD /d 0 /f >nul 2>&1
reg add "HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager" /v RotatingLockScreenOverlayEnabled /t REG_DWORD /d 0 /f >nul 2>&1

:: 复制图片到系统锁屏目录
set "SYSTEM_LOCK_PATH=C:\Windows\Web\Screen\lockscreen.jpg"
copy /Y "%IMG_PATH%" "%SYSTEM_LOCK_PATH%" >nul 2>&1

echo ✓ 注册表设置完成！
echo.
echo 锁屏壁纸路径: %IMG_PATH%
echo.
echo ================================================
echo 重要提示：需要执行以下步骤使设置生效
echo ================================================
echo.
echo 1. 打开 Windows 设置 (Win+I)
echo 2. 进入 个性化 ^> 锁屏界面
echo 3. 在"背景"下拉菜单中选择"图片"
echo 4. 点击"浏览"，选择以下文件：
echo    %IMG_PATH%
echo.
echo 设置一次后，后续脚本会自动更新此图片。
echo.

pause
