import os
import tkinter as tk
from PIL import Image
from PIL import ImageTk
from PIL.ImageTk import PhotoImage
from tkinter import ttk, filedialog
import vehicle_crash_detection
import ctypes

ctypes.windll.shcore.SetProcessDpiAwareness(1)

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BG_PRIMARY = "#0b0b0b"
BG_PANEL = "#151515"
ACCENT_RED = "#c1121f"
ACCENT_RED_HOVER = "#e01e2f"
TEXT_PRIMARY = "#f5f5f5"
TEXT_MUTED = "#b0b0b0"

class VcdUI:
    def __init__(self, root):
        self.root = root
        self.root.state('zoomed')
        self.root.title(" Vehicle Crash Detector")
        self.root.config(bg=BG_PRIMARY)
        self.title_bar_icon = PhotoImage(file=os.path.join(_BASE_DIR, "resources/icon/vehicle_crash_black.png"))
        self.root.iconphoto(False, self.title_bar_icon)
        self.content = tk.Frame(root, bg=BG_PRIMARY, width=400)
        self.content.pack(side='right', fill='both', expand=True)
        self.icon_white = Image.open(os.path.join(_BASE_DIR, "resources/icon/vehicle_crash_white.png")).resize((60, 60))
        self.icon_white = ImageTk.PhotoImage(self.icon_white)
        self.icon_black = Image.open(os.path.join(_BASE_DIR, "resources/icon/vehicle_crash_black._32.png")).resize((60, 60))
        self.icon_black = ImageTk.PhotoImage(self.icon_black)
        self.title_label = tk.Label(
            self.content,
            text=" Vehicle Crash Detector",
            bg=root["bg"],
            font=('Cascadia Code Bold', 20),
            fg=ACCENT_RED,
            compound="left",
            image=self.icon_black
        )
        self.title_label.pack(side="top", anchor="n", padx=10, pady=10)
        self.detections_update_label = tk.Label(
            self.content,
            text="",
            bg=root["bg"],
            font=('Cascadia Code Bold', 18),
            fg=TEXT_PRIMARY
        )
        self.detections_update_label.pack(side="bottom", anchor="s", padx=10, pady=60)
        self.source = "No Video Source Provide Yet !"
        self.sidebar = tk.Frame(root, bg=BG_PANEL, width=25)
        self.sidebar.pack(side='left', fill='y')
        self.border_frame = tk.Frame(self.sidebar, bg=ACCENT_RED, width=2)
        self.border_frame.pack(side='right', fill='y')
        self.sidebar_icon_label = tk.Label(self.sidebar, image=self.icon_white, bg=BG_PANEL)
        self.sidebar_icon_label.pack(side='top', pady=10)
        self.sidebar_button1 = tk.Button(
            self.sidebar,
            text='Crash Detection',
            width=25,
            height=2,
            fg=TEXT_PRIMARY,
            bg=BG_PANEL,
            activebackground=ACCENT_RED,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            font=('Cascadia Code', 10)
        )
        self.sidebar_button1.pack()
        self.sidebar_button2 = tk.Button(
            self.sidebar,
            text='Records',
            command=self.open_image_viewer,
            width=25,
            height=2,
            fg=TEXT_PRIMARY,
            bg=BG_PANEL,
            activebackground=ACCENT_RED,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            font=('Cascadia Code', 10)
        )
        self.sidebar_button2.pack()
        self.combo_label = tk.Label(
            self.content,
            text="Select a Video Source:",
            fg=TEXT_MUTED,
            bg=root["bg"],
            font=('Cascadia Code', 12)
        )
        self.combo_label.pack(side="top", anchor="n", padx=10, pady=10)
        combo_style = ttk.Style()
        combo_style.theme_use("clam")
        combo_style.configure("TCombobox", fieldbackground=BG_PANEL, background=BG_PANEL, foreground=TEXT_PRIMARY)
        self.combo_box = ttk.Combobox(self.content, values=["Video File", "Live-Camera"], state="readonly")
        self.combo_box.set("Select an option")
        self.combo_box.pack(pady=10)
        self.combo_box.bind("<<ComboboxSelected>>", self.handle_combobox)
        self.combo_box.pack(side="top", anchor="n", padx=10, pady=10)
        self.var = tk.BooleanVar()
        self.button1 = tk.Button(
            self.content,
            text="Detection \nOFF",
            width=18,
            height=3,
            fg=TEXT_PRIMARY,
            bg=ACCENT_RED,
            activebackground=ACCENT_RED_HOVER,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            command=self.toggle,
            font=('Cascadia Code', 9)
        )
        self.button1.place(relx=0, rely=0.65, anchor="w", x=50, y=-150)
        self.vc = vehicle_crash_detection.VehicleCrash(self.detections_update_label, self.content, self.button1)
        self.vc.load_model()
    def open_file(self):
        global source
        file_path = filedialog.askopenfilename()
        source = str(file_path)
        self.vc.set_source(source)
        return source
    def open_camera(self):
        global source
        source = 0
        self.vc.set_source(source)
        return source
    def handle_combobox(self, event):
        value = event.widget.get()
        if value == "Video File":
            self.open_file()
        elif value == "Live-Camera":
            self.open_camera()
    def clear_frame(self):
        keep_classes = [ttk.Combobox, tk.Button, tk.Label]
        for widget in self.content.winfo_children():
            if type(widget) not in keep_classes and type(widget.winfo_parent()) not in keep_classes:
                widget.destroy()
    def toggle(self):
        self.var.set(not self.var.get())
        if self.var.get():
            self.button1.config(text="Detection \nON")
            self.vc.run_detection()
        else:
            self.button1.config(text="Detection \nOFF")
            self.vc.stop_detection()
            self.detections_update_label.configure(text="")
            self.clear_frame()
    def open_image_viewer(self):
        self.root.withdraw()
        image_viewer_window = tk.Toplevel(self.root)
        image_viewer_window.title("Image Viewer")
        from image_data_viewer import ImageViewer
        ImageViewer(image_viewer_window)
if __name__ == '__main__':
    root = tk.Tk()
    app = VcdUI(root)
    root.mainloop()
