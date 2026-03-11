import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import datetime
import os
import processing
import sys

def resource_path(relative_path):
    """获取资源的绝对路径"""
    try:
        # PyInstaller 会创建一个临时文件夹存储资源
        base_path = sys._MEIPASS
    except Exception:
        # 如果不是打包后的环境，则使用当前路径
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def get_executable_dir():
    """获取可执行文件所在的目录"""
    if getattr(sys, 'frozen', False):
        # 如果是打包后的可执行文件
        return os.path.dirname(sys.executable)
    else:
        # 如果是脚本运行，返回当前脚本的目录
        return os.path.dirname(os.path.abspath(__file__))

class WelcomePage:
    def __init__(self, root):
        self.root = root
        self.setup_window()
        self.create_widgets()

    def setup_window(self):
        """初始化欢迎页面窗口"""
        self.root.title("欢迎使用本软件摸鱼")
        self.root.geometry("400x300")
        self.root.resizable(False, False)

    def create_widgets(self):
        """创建欢迎页面的组件"""
        # 欢迎标题
        title_label = tk.Label(
            self.root,
            text="欢迎使用本软件摸鱼",
            font=("微软雅黑", 20, "bold"),
            fg="#00A1EC"
        )
        title_label.pack(pady=20)

        # TXT 文件路径输入框
        self.txt_file_label = tk.Label(
            self.root,
            text="请输入TXT/docx文件绝对路径(去掉两端引号)",
            font=("微软雅黑", 12),
            fg="#333333"
        )
        self.txt_file_label.pack(pady=5)

        self.txt_file_entry = tk.Entry(
            self.root,
            width=40,
            font=("微软雅黑", 10)
        )
        self.txt_file_entry.pack(pady=5)

        # 起始页数输入框
        self.start_page_label = tk.Label(
            self.root,
            text="请输入起始页数（可选）:",
            font=("微软雅黑", 12),
            fg="#333333"
        )
        self.start_page_label.pack(pady=5)

        self.start_page_entry = tk.Entry(
            self.root,
            width=40,
            font=("微软雅黑", 10)
        )
        self.start_page_entry.pack(pady=5)

        # 确认按钮
        confirm_button = tk.Button(
            self.root,
            text="确认",
            command=self.on_confirm,
            bg="#00A1EC",
            fg="white",
            font=("微软雅黑", 12),
            relief="flat",
            width=10
        )
        confirm_button.pack(pady=20)

    def on_confirm(self):
        """确认按钮点击事件"""
        txt_file = self.txt_file_entry.get().strip()
        start_page = self.start_page_entry.get().strip()
        if txt_file == "TXT/docx文件绝对路径（去掉两端引号）" and start_page == "起始页数（可选）：":
            self.show_easter_egg()
            return

        # 检查 TXT 文件路径是否有效
        if not txt_file:
            messagebox.showerror("错误", "请输入 TXT 文件路径！")
            return
        if not os.path.exists(txt_file):
            messagebox.showerror("错误", "TXT 文件不存在，请重新输入！")
            return

        # 检查起始页数是否有效
        if start_page:
            try:
                start_page = int(start_page)
                if start_page < 1:
                    messagebox.showerror("错误", "起始页数必须大于 0！")
                    return
            except ValueError:
                messagebox.showerror("错误", "起始页数必须是整数！")
                return
        else:
            start_page = None

        processed_file = self.get_processed_file(txt_file)
        # 关闭欢迎页面，打开主窗口
        self.root.destroy()
        main_root = tk.Tk()
        app = CustomWindow(main_root, processed_file, start_page)
        main_root.mainloop()

    def show_easter_egg(self):
        """展示彩蛋图片"""
        # 创建新窗口
        easter_egg_window = tk.Toplevel(self.root)
        easter_egg_window.title("都给我去玩兰斯")
        easter_egg_window.geometry("600x450")
        # 加载图片
        image_path = resource_path("ALCG0000.jpg")
        image = Image.open(image_path)
        image = image.resize((600, 450), Image.LANCZOS)
        photo = ImageTk.PhotoImage(image)
        # 显示图片
        image_label = tk.Label(easter_egg_window, image=photo)
        image_label.image = photo  # 保持图片引用，避免被垃圾回收
        image_label.pack()

    def get_processed_file(self, txt_file):
        """检查是否存在已处理的文件"""
        base_name = os.path.splitext(os.path.basename(txt_file))[0]
        # 修改：使用 get_executable_dir() 获取可执行文件目录
        folder_path = os.path.join(get_executable_dir(), base_name)  # 文件夹路径

        if not os.path.exists(folder_path):
            os.makedirs(folder_path)
            processed_file = self.myprocessing(txt_file, folder_path, base_name)
            return processed_file
        if self.mydiff(txt_file, folder_path, base_name):
            processed_file = self.myprocessing(txt_file, folder_path, base_name)
            return processed_file
        processed_file = os.path.join(folder_path, f"{base_name}_processed.txt")
        return processed_file

    def myprocessing(self, txt_file, folder_path, base_name):
        """处理文件并生成处理后的文件"""
        # 这里是你处理文件的逻辑
        diff_file = os.path.join(folder_path, f"{base_name}_diff.txt")
        mtime = os.path.getmtime(txt_file)
        with open(diff_file, 'w') as f:
            f.write(str(mtime))
        processing.process_large_file(txt_file, folder_path, base_name)
        processed_file = os.path.join(folder_path, f"{base_name}_processed.txt")
        return processed_file

    def mydiff(self, txt_file, folder_path, base_name):
        diff_file = os.path.join(folder_path, f"{base_name}_diff.txt")
        if not os.path.exists(diff_file):
            return True
        if self.is_file_modified(txt_file, diff_file):
            return True
        return False

    def load_file_mtime(self, mtime_file):
        """加载保存的修改时间"""
        with open(mtime_file, 'r') as f:
            return float(f.read().strip())

    def is_file_modified(self, file_path, mtime_file):
        """检查文件是否被修改过"""
        saved_mtime = self.load_file_mtime(mtime_file)
        current_mtime = os.path.getmtime(file_path)
        if current_mtime == saved_mtime:
            return False
        else:
            return True


class CustomWindow:
    def __init__(self, root, txt_file, start_page):
        self.root = root
        self.txt_file = txt_file
        base_name = os.path.splitext(os.path.basename(txt_file))[0]
        base_name_back = base_name.replace("_processed", "")
        # 在可执行文件目录下创建同名文件夹
        executable_dir = get_executable_dir()
        self.folder_path = os.path.join(executable_dir, base_name_back)
        self.recording_file = os.path.join(self.folder_path, f"{base_name}_recording.txt")
        self.lines = self.load_txt_file()
        self.total_pages = (len(self.lines) // 10) + 1
        self.current_page = start_page if start_page is not None else self.load_last_page()
        self.setup_window()
        self.load_background_image()
        self.init_variables()
        self.create_widgets()
        self.bind_events()
        self.update_labels()

    def load_txt_file(self):
        """读取TXT文件并返回内容列表"""
        with open(self.txt_file, 'r', encoding='utf-8') as file:
            lines = file.readlines()
        return [line.strip() for line in lines]

    def load_last_page(self):
        """从recording文件中读取最新的记录页数"""
        if not os.path.exists(self.recording_file):
            return 1  # 如果recording文件不存在，默认从第1页开始

        with open(self.recording_file, 'r', encoding='utf-8') as file:
            lines = file.readlines()
            if not lines:
                return 1  # 如果文件为空，默认从第1页开始

            # 获取最后一行记录
            last_line = lines[-1].strip()
            try:
                # 提取页数
                last_page = int(last_line.split("当前页面: ")[1])
                return last_page
            except (IndexError, ValueError):
                return 1  # 如果解析失败，默认从第1页开始

    def setup_window(self):
        """初始化窗口基本属性"""
        self.root.overrideredirect(True)
        self.root.geometry("350x788")
        self.root.wm_attributes("-topmost", 1)

    def load_background_image(self):
        """加载并设置背景图片"""
        image_path = resource_path("BACK.jpg")
        image = Image.open(image_path).resize((350, 788), Image.LANCZOS)
        self.bg_image = ImageTk.PhotoImage(image)
        self.bg_label = tk.Label(self.root, image=self.bg_image)
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)

    def init_variables(self):
        """初始化所需变量"""
        self.offset_x = 0
        self.offset_y = 0
        self.is_collapsed = False
        self.is_expanding = False
        self.is_animating = False  # 防止动画重复触发
        self.original_y = self.root.winfo_y()
        self.collapsed_offset = -785  # 向上移动785像素
        self.animation_step = 60  # 每次动画移动的像素
        self.animation_delay = 15  # 动画延迟时间，毫秒

    def create_widgets(self):
        """创建并布局组件"""
        self.close_button = tk.Button(
            self.root,
            text="×",
            command=self.close_window,
            bg="#00A1EC",
            fg="white",
            relief="flat",
            font=("Segoe UI Light", 23, "normal")
        )
        self.close_button.bind("<Enter>", lambda e: self.close_button.config(bg="#007BB5"))
        self.close_button.bind("<Leave>", lambda e: self.close_button.config(bg="#00A1EC"))
        self.update_close_button_position()
        self.create_text_labels()

    def create_text_labels(self):
        """创建文字标签"""
        labels = [
            ("溜出时代银行的后门", "微软雅黑", 9, "normal", 75, 66, "#00A1EC", "white"),  # 第一个段落，字体颜色为白色
            ("", "微软雅黑", 9, "normal", 60, 211, "white", "#7F7F7F"),  # 其他段落，字体颜色为 #7F7F7F
            ("", "微软雅黑", 9, "normal", 60, 271, "white", "#7F7F7F"),
            ("", "微软雅黑", 9, "normal", 60, 330, "white", "#7F7F7F"),
            ("", "微软雅黑", 9, "normal", 60, 389, "white", "#7F7F7F"),
            ("", "微软雅黑", 9, "normal", 60, 450, "white", "#7F7F7F"),
            ("", "微软雅黑", 9, "normal", 60, 509, "white", "#7F7F7F"),
            ("", "微软雅黑", 9, "normal", 60, 568, "white", "#7F7F7F"),
            ("", "微软雅黑", 9, "normal", 60, 628, "white", "#7F7F7F"),
            ("", "微软雅黑", 9, "normal", 60, 688, "white", "#7F7F7F"),
        ]
        self.labels = []
        for text, font, size, style, x, y, bg, fg in labels:
            label = tk.Label(
                self.root,
                text="",
                font=(font, size, style),
                bg=bg,
                fg=fg
            )
            label.place(x=x, y=y)
            self.labels.append(label)

    def update_labels(self):
        """更新标签内容"""
        start_index = (self.current_page - 1) * 10
        end_index = start_index + 10
        page_lines = self.lines[start_index:end_index]

        # 如果不足10行，用“没有更多了”填充
        if len(page_lines) < 10:
            page_lines += ["没有更多了"] * (10 - len(page_lines))

        for i, label in enumerate(self.labels):
            label.config(text=page_lines[i])

    def update_close_button_position(self):
        """调整关闭按钮位置"""
        self.close_button.place(x=320, y=2, width=25, height=23)

    def bind_events(self):
        """绑定事件处理"""
        self.root.bind("<Button-1>", self.start_move)
        self.root.bind("<B1-Motion>", self.on_drag)
        self.root.bind("<ButtonRelease-1>", self.snap_to_top)
        self.root.bind("<Enter>", self.expand_window)
        self.root.bind("<Leave>", self.mouse_leave)
        self.root.bind("<MouseWheel>", self.on_mouse_wheel)

    def start_move(self, event):
        """记录鼠标左键拖动的初始位置"""
        self.offset_x = event.x
        self.offset_y = event.y

    def on_drag(self, event):
        """实现窗口的拖动功能"""
        x = self.root.winfo_x() + event.x - self.offset_x
        y = self.root.winfo_y() + event.y - self.offset_y
        self.root.geometry(f"+{x}+{y}")

    def snap_to_top(self, event):
        """窗口松开后吸附到屏幕顶部"""
        x = self.root.winfo_x()
        self.root.geometry(f"+{x}+0")

    def mouse_leave(self, event=None):
        """鼠标离开窗口时触发窗口收起"""
        if self.is_animating:
            return  # 如果正在动画，直接返回

        x, y = self.root.winfo_pointerxy()
        widget_under_cursor = self.root.winfo_containing(x, y)
        if widget_under_cursor is None:
            self.collapse_window()

    def collapse_window(self):
        """收起窗口动画"""
        if not self.is_collapsed and not self.is_animating:
            self.is_collapsed = True
            self.is_animating = True
            self.animate_move(self.root.winfo_y(), self.root.winfo_y() + self.collapsed_offset, self.collapse_finish)

    def collapse_finish(self):
        """收起动画完成后"""
        self.root.wm_attributes("-alpha", 0.01)
        self.is_animating = False

    def expand_window(self, event=None):
        """展开窗口动画"""
        if self.is_collapsed and not self.is_animating:
            self.is_collapsed = False
            self.is_animating = True
            self.root.wm_attributes("-alpha", 1.0)
            self.animate_move(self.root.winfo_y(), self.root.winfo_y() - self.collapsed_offset, self.expand_finish)

    def expand_finish(self):
        """展开动画完成后"""
        self.update_close_button_position()
        self.is_animating = False

    def animate_move(self, start_y, target_y, callback):
        """窗口位置动画"""
        step = self.animation_step if start_y < target_y else -self.animation_step
        new_y = start_y + step

        if (step > 0 and new_y >= target_y) or (step < 0 and new_y <= target_y):
            self.root.geometry(f"+{self.root.winfo_x()}+{target_y}")
            callback()
        else:
            self.root.geometry(f"+{self.root.winfo_x()}+{new_y}")
            self.root.after(self.animation_delay, lambda: self.animate_move(new_y, target_y, callback))

    def on_mouse_wheel(self, event):
        """鼠标滚轮事件处理"""
        if event.delta < 0:
            self.next_page()
        else:
            self.previous_page()

    def next_page(self):
        """下一页"""
        if self.current_page < self.total_pages:
            self.current_page += 1
            self.update_labels()

    def previous_page(self):
        """上一页"""
        if self.current_page > 1:
            self.current_page -= 1
            self.update_labels()

    def close_window(self):
        """关闭窗口并记录当前页面数和时间"""
        with open(self.recording_file, "a", encoding="utf-8") as file:
            file.write(f"{datetime.datetime.now()} - 当前页面: {self.current_page}\n")
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    welcome_page = WelcomePage(root)
    root.mainloop()