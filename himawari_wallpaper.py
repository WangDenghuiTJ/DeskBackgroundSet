#!/usr/bin/env python3
"""
Himawari 实时地球壁纸 - Windows 版本
下载向日葵8号卫星拍摄的近实时地球图像并设置为桌面背景
自动适配屏幕分辨率，居中显示地球

GitHub: https://github.com/yourname/DeskBackgroundSet
"""

import os
import subprocess
import ctypes
import glob
import shutil
from pathlib import Path
from PIL import Image

# ============================================================
# 配置区域 - 根据你的系统修改以下设置
# ============================================================

# himawaripy 可执行文件路径（留空则自动检测）
HIMAWARIPY_EXE = ""

# 任务栏高度（像素），根据你的任务栏调整
TASKBAR_MARGIN = 48

# 图像质量：4（低）、8（中）、16（高）、20（最高）
IMAGE_QUALITY = 4

# ============================================================
# 以下内容无需修改
# ============================================================

# Windows API 常量
SPI_SETDESKWALLPAPER = 0x0014
SPIF_UPDATEINIFILE = 0x01
SPIF_SENDCHANGE = 0x02

# 缓存目录
CACHE_DIR = Path(os.environ.get("LOCALAPPDATA", "")) / "himawaripy" / "Cache"

# 处理后的壁纸输出路径
WALLPAPER_OUTPUT = CACHE_DIR / "himawari-wallpaper.png"


def find_himawaripy_exe() -> str:
    """自动查找 himawaripy 可执行文件路径"""
    if HIMAWARIPY_EXE and os.path.exists(HIMAWARIPY_EXE):
        return HIMAWARIPY_EXE
    
    # 尝试使用 shutil.which 查找
    exe_path = shutil.which("himawaripy")
    if exe_path:
        return exe_path
    
    # 常见安装位置
    possible_paths = [
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Python" / "Python313" / "Scripts" / "himawaripy.exe",
        Path(os.environ.get("APPDATA", "")) / "Python" / "Python313" / "Scripts" / "himawaripy.exe",
        Path(os.environ.get("APPDATA", "")) / "Python" / "Python312" / "Scripts" / "himawaripy.exe",
        Path(os.environ.get("APPDATA", "")) / "Python" / "Python311" / "Scripts" / "himawaripy.exe",
        Path("C:/") / "Anaconda3" / "Scripts" / "himawaripy.exe",
        Path("E:/") / "Anaconda" / "Scripts" / "himawaripy.exe",
    ]
    
    for path in possible_paths:
        if path.exists():
            return str(path)
    
    raise FileNotFoundError(
        "找不到 himawaripy.exe！请在脚本顶部的 HIMAWARIPY_EXE 变量中设置正确路径。\n"
        "提示：运行 'pip show himawaripy' 查看安装位置。"
    )


def get_screen_resolution() -> tuple[int, int]:
    """获取主显示器分辨率"""
    user32 = ctypes.windll.user32
    width = user32.GetSystemMetrics(0)
    height = user32.GetSystemMetrics(1)
    return width, height


def resize_for_wallpaper(source_path: str, output_path: str, screen_size: tuple[int, int]) -> bool:
    """
    将正方形地球图像调整为适合屏幕的尺寸
    - 保持地球完整显示
    - 居中放置，但向上偏移以避免任务栏遮挡
    - 两侧填充黑色背景
    """
    try:
        screen_width, screen_height = screen_size
        
        # 打开原始图像
        with Image.open(source_path) as img:
            orig_width, orig_height = img.size
            
            # 创建黑色背景画布（屏幕尺寸）
            wallpaper = Image.new('RGB', (screen_width, screen_height), (0, 0, 0))
            
            # 任务栏高度预留
            available_height = screen_height - TASKBAR_MARGIN
            
            # 计算缩放比例，使地球完整显示在可用高度内
            scale = available_height / orig_height
            
            new_width = int(orig_width * scale)
            new_height = int(orig_height * scale)
            
            # 缩放图像
            resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # 计算位置：水平居中，垂直方向在可用区域内居中（上方）
            x_offset = (screen_width - new_width) // 2
            y_offset = (available_height - new_height) // 2
            
            # 粘贴到画布
            wallpaper.paste(resized, (x_offset, y_offset))
            
            # 保存
            wallpaper.save(output_path, 'PNG')
            print(f"图像已调整: {orig_width}x{orig_height} -> {new_width}x{new_height}")
            print(f"屏幕尺寸: {screen_width}x{screen_height}，任务栏预留: {TASKBAR_MARGIN}px")
            return True
            
    except Exception as e:
        print(f"图像处理失败: {e}")
        return False


def set_windows_wallpaper(image_path: str) -> bool:
    """使用 Windows API 设置桌面壁纸"""
    try:
        result = ctypes.windll.user32.SystemParametersInfoW(
            SPI_SETDESKWALLPAPER,
            0,
            image_path,
            SPIF_UPDATEINIFILE | SPIF_SENDCHANGE
        )
        return result != 0
    except Exception as e:
        print(f"设置壁纸失败: {e}")
        return False


def set_lock_screen_wallpaper(image_path: str) -> bool:
    """设置 Windows 锁屏壁纸 - 使用 WinRT API 强制更新"""
    
    try:
        # 1. 保存到固定路径
        local_lock_dir = Path(os.environ.get("LOCALAPPDATA", "")) / "himawaripy"
        local_lock_path = local_lock_dir / "lockscreen.jpg"
        
        # 将图片转换为 JPG 格式并保存
        with Image.open(image_path) as img:
            if img.mode in ('RGBA', 'P'):
                img = img.convert('RGB')
            img.save(str(local_lock_path), 'JPEG', quality=95)
        
        # 2. 调用外部 PowerShell 脚本设置锁屏壁纸
        script_dir = Path(__file__).parent
        ps_script_path = script_dir / "set_lockscreen.ps1"
        
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startupinfo.wShowWindow = subprocess.SW_HIDE
        
        result = subprocess.run(
            [
                "powershell", 
                "-WindowStyle", "Hidden", 
                "-ExecutionPolicy", "Bypass", 
                "-File", str(ps_script_path),
                "-ImagePath", str(local_lock_path)
            ],
            capture_output=True,
            text=True,
            startupinfo=startupinfo,
            creationflags=subprocess.CREATE_NO_WINDOW,
            timeout=30
        )
        
        return result.returncode == 0
        
    except Exception:
        return False


def get_latest_himawari_image() -> str | None:
    """获取最新的 himawari 原始图片路径（排除处理后的壁纸）"""
    pattern = str(CACHE_DIR / "himawari-*.png")
    files = glob.glob(pattern)
    # 排除处理后的壁纸文件
    files = [f for f in files if "wallpaper" not in f]
    if not files:
        return None
    # 按文件名排序（包含时间戳），获取最新的
    return max(files)


def download_himawari_image() -> bool:
    """调用 himawaripy 下载最新图片"""
    import datetime
    log_file = CACHE_DIR / "download.log"
    
    def log(msg):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] {msg}\n")
    
    try:
        log("开始下载...")
        
        # 隐藏子进程窗口
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startupinfo.wShowWindow = subprocess.SW_HIDE
        
        # 获取 himawaripy 路径
        himawaripy_exe = find_himawaripy_exe()
        
        result = subprocess.run(
            [
                himawaripy_exe,
                "-o", "10",  # 使用最大偏移，获取最接近实时的图像
                "-l", str(IMAGE_QUALITY),
                "-d", "9",
                "--dont-change"
            ],
            capture_output=True,
            text=True,
            timeout=600,  # 10 分钟超时
            startupinfo=startupinfo,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        
        if result.returncode == 0:
            log(f"下载成功: {result.stdout.strip()[-100:]}")
            return True
        else:
            log(f"下载失败 (returncode={result.returncode}): {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        log("下载超时")
        return False
    except Exception as e:
        log(f"下载异常: {e}")
        return False


def main():
    print("=" * 50)
    print("Himawari 实时地球壁纸 - Windows 版本")
    print("=" * 50)
    
    # 1. 获取屏幕分辨率
    screen_size = get_screen_resolution()
    print(f"\n检测到屏幕分辨率: {screen_size[0]}x{screen_size[1]}")
    
    # 2. 下载最新图片
    print("\n正在下载最新的地球图像...")
    if not download_himawari_image():
        print("下载失败，尝试使用现有图片...")
    
    # 3. 获取最新图片路径
    image_path = get_latest_himawari_image()
    if not image_path:
        print("错误: 未找到 himawari 图片")
        return 1
    
    print(f"\n原始图片: {image_path}")
    
    # 4. 调整图片尺寸适配屏幕
    print("正在调整图片尺寸...")
    output_path = str(WALLPAPER_OUTPUT)
    if not resize_for_wallpaper(image_path, output_path, screen_size):
        print("图片处理失败，使用原始图片")
        output_path = image_path
    
    # 5. 设置桌面壁纸
    print("\n正在设置桌面壁纸...")
    if set_windows_wallpaper(output_path):
        print("✓ 桌面壁纸设置成功！")
    else:
        print("✗ 设置桌面壁纸失败")
        return 1
    
    # 6. 设置锁屏壁纸
    print("\n正在设置锁屏壁纸...")
    if set_lock_screen_wallpaper(output_path):
        print("✓ 锁屏壁纸设置成功！")
    else:
        print("⚠ 锁屏壁纸设置可能需要手动操作")
    
    return 0


if __name__ == "__main__":
    exit(main())
