# 🌍 Himawari 实时地球壁纸 - Windows 版

自动获取向日葵8号卫星拍摄的近实时地球图像，设置为你的桌面和锁屏壁纸。每10分钟自动更新一次。

![示例效果](https://himawari8.nict.go.jp/img/D531106/1d/550/2024/01/01/000000_0_0.png)

## ✨ 功能特点

- 🛰️ 获取向日葵8号卫星的近实时地球图像（约20分钟延迟）
- 🖥️ 自动适配屏幕分辨率，地球居中显示
- 📌 底部预留任务栏空间，避免遮挡
- 🔒 同时更新桌面壁纸和锁屏壁纸
- 🔇 完全静默运行，无弹窗干扰
- ⏰ 每10分钟自动更新
- 🚀 开机自动启动

## 📋 系统要求

- Windows 10/11
- Python 3.10+（推荐 Anaconda）
- 网络连接

## 🚀 快速安装

### 步骤 1：安装 Python 依赖

```powershell
# 安装 himawaripy
pip install himawaripy -i https://pypi.tuna.tsinghua.edu.cn/simple

# 安装 Pillow（如未安装）
pip install pillow -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 步骤 2：配置脚本

1. 将本项目文件夹复制到你喜欢的位置，例如：`D:\Tools\DeskBackgroundSet`

2. 编辑 `himawari_wallpaper.py`，修改第21行的 Python 路径：
   ```python
   HIMAWARIPY_EXE = r"你的Python安装目录\Scripts\himawaripy.exe"
   ```
   
   例如：
   - Anaconda: `E:\Anaconda\Scripts\himawaripy.exe`
   - 普通 Python: `C:\Users\你的用户名\AppData\Roaming\Python\Python313\Scripts\himawaripy.exe`

3. 编辑 `himawari_silent.vbs`，修改 Python 和脚本路径：
   ```vbs
   WshShell.Run "你的Python路径\pythonw.exe 你的脚本路径\himawari_wallpaper.py", 0, False
   ```

### 步骤 3：测试运行

```powershell
# 进入项目目录
cd D:\Tools\DeskBackgroundSet

# 手动运行测试
python himawari_wallpaper.py
```

如果看到以下输出说明安装成功：
```
==================================================
Himawari 实时地球壁纸 - Windows 版本
==================================================

检测到屏幕分辨率: 1920x1080
正在下载最新的地球图像...
...
✓ 桌面壁纸设置成功！
✓ 锁屏壁纸设置成功！
```

### 步骤 4：设置定时任务

在 PowerShell 中运行（替换路径为你的实际路径）：

```powershell
# 创建每10分钟执行一次的定时任务
schtasks /create /tn "HimawariWallpaper" /tr "wscript.exe //B D:\Tools\DeskBackgroundSet\himawari_silent.vbs" /sc MINUTE /mo 10 /f
```

### 步骤 5：设置开机自启

```powershell
# 创建启动快捷方式
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Startup\HimawariWallpaper.lnk")
$Shortcut.TargetPath = "wscript.exe"
$Shortcut.Arguments = "//B D:\Tools\DeskBackgroundSet\himawari_silent.vbs"
$Shortcut.Save()
```

## 🔧 常用命令

```powershell
# 立即更新壁纸（调试模式，有输出）
python D:\Tools\DeskBackgroundSet\himawari_wallpaper.py

# 立即更新壁纸（静默模式）
wscript.exe //B D:\Tools\DeskBackgroundSet\himawari_silent.vbs

# 查看定时任务状态
schtasks /query /tn "HimawariWallpaper"

# 手动触发定时任务
schtasks /run /tn "HimawariWallpaper"

# 暂停定时任务
schtasks /change /tn "HimawariWallpaper" /disable

# 恢复定时任务
schtasks /change /tn "HimawariWallpaper" /enable

# 删除定时任务
schtasks /delete /tn "HimawariWallpaper" /f

# 查看下载日志
Get-Content "$env:LOCALAPPDATA\himawaripy\Cache\download.log" -Tail 20
```

## 🗑️ 卸载

```powershell
# 1. 删除定时任务
schtasks /delete /tn "HimawariWallpaper" /f

# 2. 删除开机启动项
Remove-Item "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Startup\HimawariWallpaper.lnk"

# 3. 删除缓存文件
Remove-Item "$env:LOCALAPPDATA\himawaripy" -Recurse -Force

# 4. 卸载 Python 包
pip uninstall himawaripy

# 5. 删除项目文件夹
Remove-Item "D:\Tools\DeskBackgroundSet" -Recurse -Force
```

## ⚙️ 自定义配置

### 修改图像质量

在 `himawari_wallpaper.py` 中找到 `download_himawari_image` 函数，修改 `-l` 参数：
- `-l 4`：低质量（默认，下载快，约5MB）
- `-l 8`：中等质量（约20MB）
- `-l 16`：高质量（约80MB）
- `-l 20`：最高质量（约200MB，需要较长下载时间）

### 修改任务栏预留空间

在 `himawari_wallpaper.py` 中找到 `resize_for_wallpaper` 函数，修改 `taskbar_margin` 变量：
```python
taskbar_margin = 48  # 默认48像素，根据你的任务栏高度调整
```

### 修改更新频率

重新创建定时任务，修改 `/mo` 参数（单位：分钟）：
```powershell
schtasks /delete /tn "HimawariWallpaper" /f
schtasks /create /tn "HimawariWallpaper" /tr "wscript.exe //B 你的路径\himawari_silent.vbs" /sc MINUTE /mo 15 /f
```

## 📁 文件说明

| 文件 | 说明 |
|------|------|
| `himawari_wallpaper.py` | 主脚本，负责下载图片、处理尺寸、设置壁纸 |
| `himawari_silent.vbs` | VBS 启动脚本，实现静默运行无弹窗 |
| `set_lockscreen.ps1` | PowerShell 脚本，使用 WinRT API 设置锁屏壁纸 |
| `setup_lockscreen.bat` | 一次性设置脚本（已废弃，可删除）|

## ❓ 常见问题

### Q: 壁纸没有更新？
A: 检查下载日志：
```powershell
Get-Content "$env:LOCALAPPDATA\himawaripy\Cache\download.log" -Tail 20
```

### Q: 锁屏壁纸没有更新？
A: 确保 `set_lockscreen.ps1` 文件存在且路径正确。

### Q: 任务栏还是遮住了地球？
A: 修改 `taskbar_margin` 参数，增加预留空间。

### Q: 下载很慢？
A: 可能是网络问题。尝试降低图像质量 `-l 4`。

## 📜 致谢

- [himawaripy](https://github.com/boramalper/himawaripy) - 原始 Python 脚本
- [日本气象厅](https://www.jma.go.jp/) - 向日葵8号卫星数据提供

## 📄 许可证

MIT License
