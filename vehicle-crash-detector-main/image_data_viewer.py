import os
import json
import tkinter as tk
from PIL import Image
from PIL import ImageTk
from PIL.ImageTk import PhotoImage
from tkinter import ttk
import ctypes
ctypes.windll.shcore.SetProcessDpiAwareness(1)

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BG_PRIMARY = "#0b0b0b"
BG_PANEL = "#151515"
ACCENT_RED = "#c1121f"
ACCENT_RED_HOVER = "#e01e2f"
TEXT_PRIMARY = "#f5f5f5"
TEXT_MUTED = "#b0b0b0"
HISTORY_FILE = os.path.join(_BASE_DIR, "outputs", "accident_history.jsonl")


class ImageViewer:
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
            font=('Cascadia Code Bold', 16),
            fg=TEXT_PRIMARY
        )
        self.detections_update_label.pack(side="bottom", anchor="s", padx=10, pady=60)
        self.source = "No Video Source Provide Yet !"
        self.menu_bar = tk.Menu(root, background=BG_PANEL, fg=TEXT_PRIMARY)
        self.root.config(menu=self.menu_bar)
        self.sidebar = tk.Frame(root, bg=BG_PANEL, width=25)
        self.sidebar.pack(side='left', fill='y')
        self.border_frame = tk.Frame(self.sidebar, bg=ACCENT_RED, width=2)
        self.border_frame.pack(side='right', fill='y')
        self.sidebar_icon_label = tk.Label(self.sidebar, image=self.icon_white, bg=BG_PANEL)
        self.sidebar_icon_label.pack(side='top', pady=10)
        self.sidebar_button1 = tk.Button(
            self.sidebar,
            text='Crash Detection',
            command=self.open_vcd,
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
            text="Select the Record Source:",
            fg=TEXT_MUTED,
            bg=root["bg"],
            font=('Cascadia Code', 12)
        )
        self.combo_label.pack(side="top", anchor="n", padx=10, pady=10)
        combo_style = ttk.Style()
        combo_style.theme_use("clam")
        combo_style.configure("TCombobox", fieldbackground=BG_PANEL, background=BG_PANEL, foreground=TEXT_PRIMARY)
        self.combo_box = ttk.Combobox(self.content, values=["Frame Images", "Inside Label Images", "Accident History"], state="readonly")
        self.combo_box.set("Select an option")
        self.combo_box.pack(pady=10)
        self.combo_box.bind("<<ComboboxSelected>>", self.handle_combobox)
        self.combo_box.pack(side="top", anchor="n", padx=10, pady=10)
        self.images_list = []
        self.image_filenames = []
        self.index = 0
        self.placeholder_img = Image.new("RGB", (1000, 600), BG_PRIMARY)
        self.placeholder_photo = ImageTk.PhotoImage(self.placeholder_img)
        self.history_records = []
        self.history_map = []
        self.current_canvas_image = None
        self.canvas = tk.Canvas(self.content, width=1000, height=600, bg=BG_PRIMARY, highlightthickness=0)
        self.canvas.pack(side="top", anchor="n", padx=10, pady=40)
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.placeholder_photo)
        self.history_listbox = tk.Listbox(
            self.content,
            width=64,
            height=12,
            bg=BG_PANEL,
            fg=TEXT_PRIMARY,
            selectbackground=ACCENT_RED,
            selectforeground=TEXT_PRIMARY,
            highlightthickness=1,
            highlightbackground=ACCENT_RED
        )
        self.history_listbox.bind("<<ListboxSelect>>", self.on_history_select)
        self.history_listbox.place(relx=1.0, rely=0.55, anchor="e", x=-30)
        self.next_button = tk.Button(
            self.content,
            text="Next Image",
            command=lambda: self.next(0),
            width=18,
            height=3,
            fg=TEXT_PRIMARY,
            bg=ACCENT_RED,
            activebackground=ACCENT_RED_HOVER,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            font=('Cascadia Code', 9)
        )
        self.next_button.place(relx=0, rely=0.5, anchor="w", x=50, y=-150)
        self.back_button = tk.Button(
            self.content,
            text="Previous Image",
            width=18,
            height=3,
            command=lambda: self.next(0),
            fg=TEXT_PRIMARY,
            bg=ACCENT_RED,
            activebackground=ACCENT_RED_HOVER,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            font=('Cascadia Code', 9)
        )
        self.back_button.place(relx=0, rely=0.65, anchor="w", x=50, y=-150)

    def handle_combobox(self, event):
        value = event.widget.get()
        if value == "Frame Images":
            source = os.path.join(_BASE_DIR, "outputs/frame_img")
            self.set_img_directory(source)
            self.detections_update_label.config(text="Folder : " + source)
            self.history_listbox.delete(0, tk.END)
            self.refresh_canvas()
        elif value == "Inside Label Images":
            source = os.path.join(_BASE_DIR, "outputs/inside_label_img")
            self.set_img_directory(source)
            self.detections_update_label.config(text="Folder : " + source)
            self.history_listbox.delete(0, tk.END)
            self.refresh_canvas()
        elif value == "Accident History":
            self.refresh_canvas()
            self.load_history_records()

    def frame_img(self):
        file_path = os.path.join(_BASE_DIR, "outputs/frame_img")
        source = str(file_path)
        return source

    def inside_label_img(self):
        file_path = os.path.join(_BASE_DIR, "outputs/inside_label_img")
        self.source = str(file_path)
        return self.source

    def refresh_canvas(self):
        self.canvas.update()
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.placeholder_photo)

    def set_img_directory(self, source):
        self.images_list.clear()
        self.image_filenames.clear()
        for filename in os.listdir(source):
            if filename.endswith(".jpg") or filename.endswith(".png"):
                image = Image.open(os.path.join(source, filename))
                image = image.resize((1000, 600), resample=Image.Resampling.LANCZOS)
                photo_image = ImageTk.PhotoImage(image)
                self.images_list.append(photo_image)
                self.image_filenames.append(filename)

    def load_history_records(self):
        self.history_records = []
        self.history_map = []
        self.history_listbox.delete(0, tk.END)
        if not os.path.exists(HISTORY_FILE):
            self.detections_update_label.config(text="No accident history found yet")
            return
        with open(HISTORY_FILE, "r", encoding="utf-8") as history_file:
            for line in history_file:
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                    self.history_records.append(record)
                except json.JSONDecodeError:
                    continue
        if not self.history_records:
            self.detections_update_label.config(text="No accident history found yet")
            return
        self.history_records.reverse()
        for idx, record in enumerate(self.history_records):
            ts = record.get("timestamp", "Unknown Time")
            src = record.get("source", "Unknown Source")
            sms_status = record.get("sms_status", "SMS status unknown")
            email_status = record.get("email_status", "Email status unknown")
            self.history_listbox.insert(tk.END, f"{idx + 1}. {ts} | {src} | {email_status} | {sms_status}")
            self.history_map.append(record)
        self.detections_update_label.config(text=f"History Loaded : {len(self.history_records)} records")

    def on_history_select(self, event):
        if not self.history_listbox.curselection():
            return
        idx = self.history_listbox.curselection()[0]
        if idx >= len(self.history_map):
            return
        record = self.history_map[idx]
        frame_path = record.get("frame_image", "")
        if not frame_path or (not os.path.exists(frame_path)):
            self.detections_update_label.config(text="Record image missing on disk")
            return
        image = Image.open(frame_path)
        image = image.resize((1000, 600), resample=Image.Resampling.LANCZOS)
        photo_image = ImageTk.PhotoImage(image)
        self.canvas.create_image(0, 0, anchor=tk.NW, image=photo_image)
        self.current_canvas_image = photo_image
        self.detections_update_label.config(text=f"Record : {record.get('timestamp', 'Unknown')}")

    def next(self, index):
        if not self.images_list:
            return
        if index == len(self.images_list) - 1:
            return
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.images_list[index + 1])
        self.detections_update_label.config(text="Image File : " + self.image_filenames[index + 1])
        next_button = tk.Button(
            self.content,
            text="Next Image",
            command=lambda: self.next(index + 1),
            width=18,
            height=3,
            fg=TEXT_PRIMARY,
            bg=ACCENT_RED,
            activebackground=ACCENT_RED_HOVER,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            font=('Cascadia Code', 9)
        )
        next_button.place(relx=0, rely=0.5, anchor="w", x=50, y=-150)
        back_button = tk.Button(
            self.content,
            text="Previous Image",
            width=18,
            height=3,
            command=lambda: self.back(index + 1),
            fg=TEXT_PRIMARY,
            bg=ACCENT_RED,
            activebackground=ACCENT_RED_HOVER,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            font=('Cascadia Code', 9)
        )
        back_button.place(relx=0, rely=0.65, anchor="w", x=50, y=-150)

    def back(self, index):
        if not self.images_list:
            return
        if index == 0:
            return
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.images_list[index - 1])
        self.detections_update_label.config(text="Image File : " + self.image_filenames[index - 1])
        next_button = tk.Button(
            self.content,
            text="Next Image",
            command=lambda: self.next(index - 1),
            width=18,
            height=3,
            fg=TEXT_PRIMARY,
            bg=ACCENT_RED,
            activebackground=ACCENT_RED_HOVER,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            font=('Cascadia Code', 9)
        )
        next_button.place(relx=0, rely=0.5, anchor="w", x=50, y=-150)
        back_button = tk.Button(
            self.content,
            text="Previous Image",
            width=18,
            height=3,
            command=lambda: self.back(index - 1),
            fg=TEXT_PRIMARY,
            bg=ACCENT_RED,
            activebackground=ACCENT_RED_HOVER,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            font=('Cascadia Code', 9)
        )
        back_button.place(relx=0, rely=0.65, anchor="w", x=50, y=-150)

    def open_vcd(self):
        self.root.withdraw()
        vcd_window = tk.Toplevel(self.root)
        vcd_window.title("VCD")
        from vcd_ui import VcdUI
        VcdUI(vcd_window)


if __name__ == '__main__':
    root = tk.Tk()
    app = ImageViewer(root)
    root.mainloop()
