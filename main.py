import sys
import os
import json
import time
import winsound
import tkinter as tk
from datetime import datetime
import customtkinter as ctk
from PIL import Image, ImageTk

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

if getattr(sys, 'frozen', False):
    DATA_FILE = os.path.join(os.path.dirname(sys.executable), "agenda_datos.json")
else:
    DATA_FILE = "agenda_datos.json"

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class FocusRabbitApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.overrideredirect(True)
        self.geometry("600x650+300+150")
        self.configure(fg_color="#0B101B")

        self.is_compact = False
        self.running = False
        self.time_left = 0
        self.tasks = []
        self.current_task_index = None
        self.selected_priority = 1
        self.led_buttons = []
        self.marquee_text = "Modo Compacto - FocusRabbit"
        self.marquee_offset = 0
        self.marquee_job = None

        # Variables para pergamino animado compacto
        self.barra_enrollada = False
        self.animating_scroll = False

        # Variables para redimensionamiento y movimiento
        self.mouse_x = 0
        self.mouse_y = 0
        self.redimensionando = False
        self.resize_mode = None
        self.resize_start_x = 0
        self.resize_start_y = 0
        self.start_w = 600
        self.start_h = 650

        self.load_data()
        self.init_ui()
        self.countdown()

    def init_ui(self):
        if self.marquee_job:
            self.after_cancel(self.marquee_job)
            self.marquee_job = None

        for widget in self.winfo_children():
            widget.destroy()

        if self.is_compact:
            initial_w = 165 if self.barra_enrollada else 480
            self.geometry(f"{initial_w}x44+{self.winfo_x()}+{self.winfo_y()}")
            self.attributes("-topmost", True)
            self.build_compact_ui()
        else:
            self.geometry(f"600x650+{self.winfo_x()}+{self.winfo_y()}")
            self.attributes("-topmost", False)
            self.build_full_ui()

    def build_full_ui(self):
        main_frame = ctk.CTkFrame(self, fg_color="#0B101B", corner_radius=0, border_width=1, border_color="#00F0FF")
        main_frame.pack(fill="both", expand=True)

        header = ctk.CTkFrame(main_frame, fg_color="#101726", height=40, corner_radius=0)
        header.pack(fill="x", side="top")
        header.bind("<Button-1>", self.start_move)
        header.bind("<B1-Motion>", self.do_move)

        icon_path = resource_path("icono.png")
        if os.path.exists(icon_path):
            try:
                pil_img = Image.open(icon_path).resize((24, 24))
                self.icon_img = ImageTk.PhotoImage(pil_img)
                lbl_icon = ctk.CTkLabel(header, image=self.icon_img, text="")
                lbl_icon.pack(side="left", padx=10)
                lbl_icon.bind("<Button-1>", self.start_move)
                lbl_icon.bind("<B1-Motion>", self.do_move)
            except Exception:
                pass

        title_lbl = ctk.CTkLabel(header, text="FocusRabbit - Teite Studio", font=("Segoe UI", 13, "bold"), text_color="#00F0FF")
        title_lbl.pack(side="left", padx=5)
        title_lbl.bind("<Button-1>", self.start_move)
        title_lbl.bind("<B1-Motion>", self.do_move)

        btn_close = ctk.CTkButton(header, text="✕", width=30, height=30, fg_color="transparent", hover_color="#FF3B30", command=self.destroy)
        btn_close.pack(side="right", padx=5, pady=5)

        btn_min = ctk.CTkButton(header, text="🗕", width=30, height=30, fg_color="transparent", hover_color="#202A40", command=self.toggle_compact)
        btn_min.pack(side="right", padx=2, pady=5)

        self.ticker_frame = ctk.CTkFrame(main_frame, fg_color="#151D30", height=35, corner_radius=6)
        self.ticker_frame.pack(fill="x", padx=15, pady=10)
        self.ticker_label = ctk.CTkLabel(self.ticker_frame, text="No hay tarea activa seleccionada.", font=("Segoe UI", 11), text_color="#00E5FF")
        self.ticker_label.pack(side="left", padx=15, pady=5)

        timer_frame = ctk.CTkFrame(main_frame, fg_color="#101726", corner_radius=10, border_width=1, border_color="#202A40")
        timer_frame.pack(fill="x", padx=15, pady=5)

        self.timer_display = ctk.CTkLabel(timer_frame, text="00:00:00", font=("Segoe UI", 42, "bold"), text_color="#FFFFFF")
        self.timer_display.pack(pady=10)
        self.update_timer_display()

        btn_container = ctk.CTkFrame(timer_frame, fg_color="transparent")
        btn_container.pack(pady=5)

        ctk.CTkButton(btn_container, text="Iniciar", fg_color="#00E5FF", text_color="#0B101B", font=("Segoe UI", 11, "bold"), width=90, command=self.start_timer).pack(side="left", padx=5)
        ctk.CTkButton(btn_container, text="Pausar", fg_color="#FF9500", text_color="#0B101B", font=("Segoe UI", 11, "bold"), width=90, command=self.pause_timer).pack(side="left", padx=5)
        ctk.CTkButton(btn_container, text="Reiniciar", fg_color="#8E8E93", text_color="#0B101B", font=("Segoe UI", 11, "bold"), width=90, command=self.reset_timer).pack(side="left", padx=5)

        form_frame = ctk.CTkFrame(main_frame, fg_color="#101726", corner_radius=10, border_width=1, border_color="#202A40")
        form_frame.pack(fill="x", padx=15, pady=10)

        row1 = ctk.CTkFrame(form_frame, fg_color="transparent")
        row1.pack(fill="x", padx=10, pady=5)
        self.entry_title = ctk.CTkEntry(row1, placeholder_text="Título de la tarea...", font=("Segoe UI", 12), width=320)
        self.entry_title.pack(side="left", padx=2, expand=True, fill="x")
        
        self.entry_hours = ctk.CTkEntry(row1, placeholder_text="HH", font=("Segoe UI", 12), width=45)
        self.entry_hours.pack(side="left", padx=2)
        self.entry_mins = ctk.CTkEntry(row1, placeholder_text="MM", font=("Segoe UI", 12), width=45)
        self.entry_mins.pack(side="left", padx=2)

        row2 = ctk.CTkFrame(form_frame, fg_color="transparent")
        row2.pack(fill="x", padx=10, pady=5)
        self.entry_desc = ctk.CTkEntry(row2, placeholder_text="Notas o descripción opcional...", font=("Segoe UI", 12))
        self.entry_desc.pack(side="left", padx=2, fill="x", expand=True)

        self.eisen_desc_lbl = ctk.CTkLabel(form_frame, text="Hacer ya (Urgente e Importante)", font=("Segoe UI", 10), text_color="#FF3B30")
        self.eisen_desc_lbl.pack(pady=2)

        leds_container = ctk.CTkFrame(form_frame, fg_color="transparent")
        leds_container.pack(pady=2)

        colors = [("#FF3B30", "Hacer ya"), 
                  ("#00E5FF", "Planificar"), 
                  ("#FF9500", "Delegar"), 
                  ("#8E8E93", "Eliminar")]
        
        for i, (col, desc) in enumerate(colors, start=1):
            btn_led = ctk.CTkButton(leds_container, text="", width=20, height=20, corner_radius=10, fg_color=col, hover_color=col, command=lambda p=i: self.set_priority(p))
            btn_led.pack(side="left", padx=4)
            self.led_buttons.append(btn_led)

        ctk.CTkButton(form_frame, text="+ Agregar Tarea", fg_color="#00F0FF", text_color="#0B101B", font=("Segoe UI", 11, "bold"), command=self.add_task).pack(pady=8)

        self.tasks_container = ctk.CTkScrollableFrame(main_frame, fg_color="#101726", corner_radius=10, height=140)
        self.tasks_container.pack(fill="both", expand=True, padx=15, pady=5)

        self.refresh_tasks_ui()

        footer_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        footer_frame.pack(side="bottom", fill="x", padx=15, pady=4)
        
        footer = ctk.CTkLabel(footer_frame, text="Creado por Teite Studio Interactive", font=("Segoe UI", 10), text_color="#8E8E93")
        footer.pack(side="left")

        resize_grip = ctk.CTkLabel(footer_frame, text="↘", font=("Segoe UI", 12, "bold"), text_color="#00F0FF", cursor="size_nw_se")
        resize_grip.pack(side="right")
        resize_grip.bind("<Button-1>", lambda e: self.start_resize(e, "full"))
        resize_grip.bind("<B1-Motion>", self.do_resize)
        resize_grip.bind("<ButtonRelease-1>", self.end_resize)

    def build_compact_ui(self):
        main_frame = ctk.CTkFrame(self, fg_color="#0B101B", corner_radius=0, border_width=1, border_color="#00F0FF")
        main_frame.pack(fill="both", expand=True)
        
        # Vincular arrastre en el panel contenedor compacto
        main_frame.bind("<Button-1>", self.start_move)
        main_frame.bind("<B1-Motion>", self.do_move)

        btn_close = ctk.CTkButton(main_frame, text="✕", width=26, height=26, fg_color="transparent", hover_color="#FF3B30", command=self.destroy)
        btn_close.pack(side="right", padx=5, pady=8)

        btn_expand = ctk.CTkButton(main_frame, text="🗖", width=26, height=26, fg_color="transparent", hover_color="#202A40", command=self.toggle_compact)
        btn_expand.pack(side="right", padx=2, pady=8)

        # Reloj compacto con cursor 'fleur' y eventos de arrastre
        self.compact_timer_lbl = ctk.CTkLabel(main_frame, text=self.format_time(self.time_left), font=("Segoe UI", 12, "bold"), text_color="#FFFFFF", cursor="fleur")
        self.compact_timer_lbl.pack(side="right", padx=10, pady=8)
        self.compact_timer_lbl.bind("<Button-1>", self.start_move)
        self.compact_timer_lbl.bind("<B1-Motion>", self.do_move)

        # Botón ↔ de pergamino animado
        resize_left = ctk.CTkLabel(main_frame, text="↔", font=("Segoe UI", 11, "bold"), text_color="#00F0FF", cursor="hand2")
        resize_left.pack(side="left", padx=(8, 2), pady=8)
        resize_left.bind("<Button-1>", self.toggle_pergamino)

        # Canvas para cinta noticiera adaptable
        self.canvas_ticker = tk.Canvas(main_frame, bg="#0B101B", highlightthickness=0, height=30, cursor="fleur")
        if not self.barra_enrollada:
            self.canvas_ticker.pack(side="left", fill="both", expand=True, padx=5, pady=6)
        self.canvas_ticker.bind("<Button-1>", self.start_move)
        self.canvas_ticker.bind("<B1-Motion>", self.do_move)

        if self.current_task_index is not None and 0 <= self.current_task_index < len(self.tasks):
            t = self.tasks[self.current_task_index]
            p_map = {1: "[Hacer Ya]", 2: "[Planificar]", 3: "[Delegar]", 4: "[Eliminar]"}
            self.marquee_text = f"{p_map.get(t['priority'], '')} {t['title']} - {t['desc']}   ***   "
        else:
            self.marquee_text = "Modo Compacto - FocusRabbit - Selecciona una tarea   ***   "

        self.marquee_offset = 0.0
        if not self.barra_enrollada:
            self.animar_cinta()

    def toggle_pergamino(self, event=None):
        if self.animating_scroll:
            return
        self.barra_enrollada = not self.barra_enrollada
        if not self.barra_enrollada:
            if hasattr(self, 'canvas_ticker'):
                self.canvas_ticker.pack(side="left", fill="both", expand=True, padx=5, pady=6)
        self.animar_pergamino()

    def animar_pergamino(self):
        self.animating_scroll = True
        current_w = self.winfo_width()
        target_w = 165 if self.barra_enrollada else 480
        step = 28

        borde_derecho = self.winfo_x() + current_w

        if current_w > target_w:
            new_w = max(target_w, current_w - step)
        elif current_w < target_w:
            new_w = min(target_w, current_w + step)
        else:
            self.animating_scroll = False
            if self.barra_enrollada:
                if hasattr(self, 'canvas_ticker'):
                    self.canvas_ticker.pack_forget()
            else:
                self.animar_cinta()
            return

        nuevo_x = borde_derecho - new_w
        self.geometry(f"{new_w}x44+{nuevo_x}+{self.winfo_y()}")
        self.after(12, self.animar_pergamino)

    def animar_cinta(self):
        if self.is_compact and not self.barra_enrollada and hasattr(self, 'canvas_ticker'):
            self.canvas_ticker.delete("ticker_item")
            w = self.canvas_ticker.winfo_width()
            if w < 10:
                w = 200
            full_str = self.marquee_text * 4
            self.canvas_ticker.create_text(-self.marquee_offset, 15, text=full_str, anchor="w", fill="#00E5FF", font=("Segoe UI", 11, "bold"), tags="ticker_item")
            
            bbox = self.canvas_ticker.bbox("ticker_item")
            if bbox:
                text_width = bbox[2] - bbox[0]
                if self.marquee_offset >= (text_width / 4):
                    self.marquee_offset = 0.0

            self.marquee_offset += 1.5
            self.marquee_job = self.after(30, self.animar_cinta)

    def start_move(self, event):
        if self.redimensionando:
            return
        self.x = event.x
        self.y = event.y

    def do_move(self, event):
        if self.redimensionando:
            return
        dx = event.x - self.x
        dy = event.y - self.y
        self.geometry(f="+{self.winfo_x() + dx}+{self.winfo_y() + dy}")

    def start_resize(self, event, mode):
        self.redimensionando = True
        self.resize_mode = mode
        self.resize_start_x = event.x_root
        self.resize_start_y = event.y_root
        self.start_w = self.winfo_width()
        self.start_h = self.winfo_height()

    def do_resize(self, event):
        if not self.redimensionando:
            return
        dx = event.x_root - self.resize_start_x
        dy = event.y_root - self.resize_start_y
        screen_w = self.winfo_screenwidth()
        
        if self.resize_mode == "full":
            new_w = max(420, min(screen_w - self.winfo_x(), self.start_w + dx))
            new_h = max(520, self.start_h + dy)
            self.geometry(f"{new_w}x{new_h}")

    def end_resize(self, event):
        self.redimensionando = False

    def toggle_compact(self):
        self.is_compact = not self.is_compact
        self.init_ui()

    def set_priority(self, p):
        self.selected_priority = p
        descs = {
            1: "Hacer ya (Urgente e Importante)",
            2: "Planificar (Importante, no urgente)",
            3: "Delegar / Acortar (Urgente, no importante)",
            4: "Eliminar / Opcional (Ni urgente ni importante)"
        }
        self.eisen_desc_lbl.configure(text=descs[p])

    def add_task(self):
        title = self.entry_title.get().strip()
        if not title:
            return
        desc = self.entry_desc.get().strip()
        try:
            h = int(self.entry_hours.get().strip() or 0)
            m = int(self.entry_mins.get().strip() or 0)
        except ValueError:
            h, m = 0, 0

        total_secs = (h * 3600) + (m * 60)
        if total_secs == 0:
            total_secs = 1500

        task = {
            "title": title,
            "desc": desc,
            "seconds": total_secs,
            "priority": self.selected_priority,
            "completed": False
        }

        self.tasks.append(task)
        self.tasks.sort(key=lambda x: x["priority"])
        self.save_data()
        self.refresh_tasks_ui()

        self.entry_title.delete(0, "end")
        self.entry_desc.delete(0, "end")
        self.entry_hours.delete(0, "end")
        self.entry_mins.delete(0, "end")

    def refresh_tasks_ui(self):
        for widget in self.tasks_container.winfo_children():
            widget.destroy()

        for idx, task in enumerate(self.tasks):
            card = ctk.CTkFrame(self.tasks_container, fg_color="#151D30", corner_radius=8, height=56)
            card.pack(fill="x", pady=4, padx=4)
            card.pack_propagate(False)

            colors = {1: "#FF3B30", 2: "#00E5FF", 3: "#FF9500", 4: "#8E8E93"}
            indicator = ctk.CTkFrame(card, fg_color=colors[task["priority"]], width=8, corner_radius=4)
            indicator.pack(side="left", fill="y", padx=(0, 8))

            info_frame = ctk.CTkFrame(card, fg_color="transparent")
            info_frame.pack(side="left", fill="both", expand=True, padx=2, pady=4)

            status_txt = "✔ " if task["completed"] else ""
            lbl_title = ctk.CTkLabel(info_frame, text=f"{status_txt}{task['title']} ({self.format_time(task['seconds'])})", font=("Segoe UI", 11, "bold"), text_color="#FFFFFF", anchor="w")
            lbl_title.pack(fill="x", anchor="w")

            desc_text = task["desc"] if task["desc"] else "Sin notas adicionales"
            lbl_desc = ctk.CTkLabel(info_frame, text=desc_text, font=("Segoe UI", 9), text_color="#8E8E93", anchor="w")
            lbl_desc.pack(fill="x", anchor="w")

            btn_del = ctk.CTkButton(card, text="🗑", width=30, height=26, fg_color="transparent", hover_color="#FF3B30", text_color="#FFFFFF", command=lambda i=idx: self.delete_task(i))
            btn_del.pack(side="right", padx=2)

            btn_play = ctk.CTkButton(card, text="▶", width=30, height=26, fg_color="#00F0FF", text_color="#0B101B", font=("Segoe UI", 11, "bold"), command=lambda i=idx: self.select_task(i))
            btn_play.pack(side="right", padx=2)

    def select_task(self, idx):
        self.current_task_index = idx
        task = self.tasks[idx]
        self.time_left = task["seconds"]
        self.update_timer_display()
        if not self.is_compact:
            self.ticker_label.configure(text=f"Activa: {task['title']} - {self.format_time(self.time_left)}")
        else:
            p_map = {1: "[Hacer Ya]", 2: "[Planificar]", 3: "[Delegar]", 4: "[Eliminar]"}
            self.marquee_text = f"{p_map.get(task['priority'], '')} {task['title']} - {task['desc']}   ***   "

    def delete_task(self, idx):
        del self.tasks[idx]
        if self.current_task_index == idx:
            self.current_task_index = None
            self.time_left = 0
            self.update_timer_display()
            if not self.is_compact:
                self.ticker_label.configure(text="No hay tarea activa seleccionada.")
            else:
                self.marquee_text = "Modo Compacto - FocusRabbit - Selecciona una tarea   ***   "
        elif self.current_task_index is not None and self.current_task_index > idx:
            self.current_task_index -= 1
        self.save_data()
        self.refresh_tasks_ui()

    def start_timer(self):
        if not self.running and self.time_left > 0:
            self.running = True

    def pause_timer(self):
        self.running = False

    def reset_timer(self):
        self.running = False
        if self.current_task_index is not None:
            self.time_left = self.tasks[self.current_task_index]["seconds"]
        else:
            self.time_left = 0
        self.update_timer_display()

    def countdown(self):
        if self.running and self.time_left > 0:
            self.time_left -= 1
            self.update_timer_display()
            if self.current_task_index is not None:
                task = self.tasks[self.current_task_index]
                if not self.is_compact:
                    self.ticker_label.configure(text=f"Activa: {task['title']} - {self.format_time(self.time_left)}")
        elif self.running and self.time_left == 0:
            self.running = False
            try:
                winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
            except Exception:
                pass
            if self.current_task_index is not None:
                self.tasks[self.current_task_index]["completed"] = True
                self.save_data()
                self.refresh_tasks_ui()
        self.after(1000, self.countdown)

    def update_timer_display(self):
        t_str = self.format_time(self.time_left)
        if hasattr(self, 'timer_display') and self.timer_display.winfo_exists():
            self.timer_display.configure(text=t_str)
        if hasattr(self, 'compact_timer_lbl') and self.compact_timer_lbl.winfo_exists():
            self.compact_timer_lbl.configure(text=t_str)

    def format_time(self, total_seconds):
        m, s = divmod(total_seconds, 60)
        h, m = divmod(m, 60)
        return f"{h:02d}:{m:02d}:{s:02d}"

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    self.tasks = json.load(f)
            except Exception:
                self.tasks = []

    def save_data(self):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.tasks, f, ensure_ascii=False, indent=4)
        except Exception:
            pass

if __name__ == "__main__":
    app = FocusRabbitApp()
    app.mainloop()
