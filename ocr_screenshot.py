import subprocess
import pyperclip
import os
import tempfile
import sys

def main():
    print("准备截图...")
    
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
        screenshot_path = tmp.name
    
    cmd = ['/usr/sbin/screencapture', '-i', screenshot_path]
    
    try:
        print("请选择截图区域...")
        result = subprocess.run(cmd, check=True, timeout=60, capture_output=True)
        print("截图完成")
        
        if not os.path.exists(screenshot_path):
            print("错误：截图文件不存在")
            return
        
        file_size = os.path.getsize(screenshot_path)
        print(f"截图文件大小: {file_size} bytes")
        
        if file_size == 0:
            print("错误：截图文件为空")
            os.unlink(screenshot_path)
            return
        
        print("正在识别文本...")
        
        from ocrmac import ocrmac
        
        ocr_result = ocrmac.OCR(screenshot_path, language_preference=['zh-Hans', 'en-US'])
        annotations = ocr_result.recognize()
        
        os.unlink(screenshot_path)
        
        if not annotations:
            print("未识别到文本")
            return
        
        text = '\n'.join([item[0] for item in annotations])
        
        pyperclip.copy(text.strip())
        
        print("\n" + "=" * 60)
        print("识别结果已复制到剪贴板：")
        print("-" * 60)
        print(text.strip())
        print("-" * 60)
        
    except subprocess.TimeoutExpired:
        print("错误：截图超时")
        if os.path.exists(screenshot_path):
            os.unlink(screenshot_path)
        sys.exit(1)
    except subprocess.CalledProcessError as e:
        print(f"错误：截图失败 ({e.returncode})")
        if e.stderr:
            print(f"错误信息: {e.stderr.decode()}")
        if os.path.exists(screenshot_path):
            os.unlink(screenshot_path)
        sys.exit(1)
    except Exception as e:
        print(f"错误：{str(e)}")
        import traceback
        traceback.print_exc()
        if os.path.exists(screenshot_path):
            os.unlink(screenshot_path)
        sys.exit(1)

if __name__ == "__main__":
    main()