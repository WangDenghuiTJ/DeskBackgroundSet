' Himawari 实时地球壁纸 - 静默启动脚本
' 使用 WScript.Shell 以隐藏模式运行 Python 脚本
' 
' 使用说明:
' 1. 修改下面的 pythonPath 为你的 Python 安装路径
' 2. 修改 scriptPath 为 himawari_wallpaper.py 的完整路径

' ============================================================
' 配置区域 - 根据你的系统修改以下路径
' ============================================================

' Python 解释器路径（使用 pythonw.exe 以避免弹出窗口）
pythonPath = "E:\Anaconda\pythonw.exe"

' 主脚本路径
scriptPath = "e:\code\PyCharm\DeskBackgroundSet\himawari_wallpaper.py"

' ============================================================
' 以下内容无需修改
' ============================================================

Set WshShell = CreateObject("WScript.Shell")
WshShell.Run """" & pythonPath & """ """ & scriptPath & """", 0, False
Set WshShell = Nothing
