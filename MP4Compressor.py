import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import subprocess
import threading
import sys

class MP4CompressorApp:
    def __init__(self, master):
        self.master = master
        master.title("Compressor de MP4 de Alta Qualidade")
        master.geometry("650x500")
        master.resizable(False, False)

        # Define o ícone (funciona no .py e no .exe)
        try:
            base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
            icon_path = os.path.join(base_path, "icone.ico")
            master.iconbitmap(icon_path)
        except Exception:
            pass  # Se não achar o ícone, ignora

        # Paleta inspirada no design do Squarespace
        bg_color = "#1c1c1c"
        fg_color = "#ffffff"
        sub_fg_color = "#cccccc"
        accent_color = "#ffffff"
        button_color = "#2a2a2a"
        progress_color = "#0056b3"

        master.configure(bg=bg_color)

        # Estilos do ttk
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("TFrame", background=bg_color)
        self.style.configure("TLabel", background=bg_color, foreground=fg_color, font=("Segoe UI", 11))
        self.style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"), foreground=accent_color, background=bg_color)
        self.style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=8,
                             background=button_color, foreground=fg_color)
        self.style.map("TButton",
                       background=[("active", progress_color)],
                       foreground=[("active", "#ffffff")])
        self.style.configure("Horizontal.TScale", background=bg_color)
        self.style.configure("TProgressbar",
                             troughcolor=button_color,
                             background=progress_color,
                             thickness=20)

        # Variáveis
        self.input_folder_path = tk.StringVar()
        self.output_folder_path = tk.StringVar()
        self.quality_crf = tk.IntVar(value=23)
        self.preset_var = tk.StringVar(value="medium")
        self.status_message = tk.StringVar()
        self.progress_var = tk.DoubleVar(value=0)

        self.create_widgets(fg_color, sub_fg_color)

    def create_widgets(self, fg_color, sub_fg_color):
        main_frame = ttk.Frame(self.master, padding="20 20 20 20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Título
        title_label = ttk.Label(main_frame, text="Compressor de Vídeos MP4", style="Title.TLabel")
        title_label.pack(pady=15)

        # Pasta de Entrada
        input_frame = ttk.Frame(main_frame)
        input_frame.pack(pady=10, fill=tk.X)
        ttk.Label(input_frame, text="📂 Pasta de Origem:").pack(side=tk.LEFT, padx=5)
        ttk.Entry(input_frame, textvariable=self.input_folder_path, width=45, font=("Segoe UI", 10)).pack(side=tk.LEFT, expand=True, fill=tk.X)
        ttk.Button(input_frame, text="Selecionar", command=self.select_input_folder).pack(side=tk.LEFT, padx=5)

        # Pasta de Saída
        output_frame = ttk.Frame(main_frame)
        output_frame.pack(pady=10, fill=tk.X)
        ttk.Label(output_frame, text="💾 Pasta de Destino:").pack(side=tk.LEFT, padx=5)
        ttk.Entry(output_frame, textvariable=self.output_folder_path, width=45, font=("Segoe UI", 10)).pack(side=tk.LEFT, expand=True, fill=tk.X)
        ttk.Button(output_frame, text="Selecionar", command=self.select_output_folder).pack(side=tk.LEFT, padx=5)

        # Opções de Qualidade (CRF)
        quality_frame = ttk.Frame(main_frame)
        quality_frame.pack(pady=10, fill=tk.X)
        ttk.Label(quality_frame, text="🎥 Qualidade (CRF):", width=20).pack(side=tk.LEFT, padx=5)
        ttk.Scale(quality_frame, variable=self.quality_crf, from_=18, to=30, orient=tk.HORIZONTAL, length=250,
                  command=self.update_crf_label).pack(side=tk.LEFT, expand=True, fill=tk.X)
        self.crf_label = ttk.Label(quality_frame, text=f"CRF: {self.quality_crf.get()}", foreground=sub_fg_color)
        self.crf_label.pack(side=tk.LEFT, padx=5)

        # Opções de Preset
        preset_frame = ttk.Frame(main_frame)
        preset_frame.pack(pady=10, fill=tk.X)
        ttk.Label(preset_frame, text="⚡ Preset:", width=20).pack(side=tk.LEFT, padx=5)
        preset_options = ["ultrafast", "superfast", "veryfast", "faster", "fast",
                          "medium", "slow", "slower", "veryslow"]
        ttk.OptionMenu(preset_frame, self.preset_var, self.preset_var.get(), *preset_options).pack(side=tk.LEFT, expand=True, fill=tk.X)

        # Botão Comprimir
        ttk.Button(main_frame, text="🚀 Comprimir Vídeos", command=self.start_compression_thread).pack(pady=20)

        # Barra de Progresso
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var, maximum=100, mode="determinate", length=500)
        self.progress_bar.pack(pady=15, fill=tk.X)

        # Status
        ttk.Label(main_frame, textvariable=self.status_message, font=("Segoe UI", 9, "italic"), foreground=sub_fg_color).pack(pady=5)

    def update_crf_label(self, val):
        self.crf_label.config(text=f"CRF: {int(float(val))}")

    def select_input_folder(self):
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            self.input_folder_path.set(folder_selected)

    def select_output_folder(self):
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            self.output_folder_path.set(folder_selected)

    def start_compression_thread(self):
        input_folder = self.input_folder_path.get()
        output_folder = self.output_folder_path.get()

        if not input_folder or not os.path.isdir(input_folder):
            messagebox.showerror("Erro", "Por favor, selecione uma pasta de origem válida.")
            return
        if not output_folder or not os.path.isdir(output_folder):
            messagebox.showerror("Erro", "Por favor, selecione uma pasta de destino válida.")
            return

        self.status_message.set("Iniciando compressão...")
        self.progress_var.set(0)
        compression_thread = threading.Thread(target=self.compress_videos, args=(input_folder, output_folder))
        compression_thread.start()

    def compress_videos(self, input_folder, output_folder):
        video_files = [f for f in os.listdir(input_folder) if f.lower().endswith(".mp4")]
        total_files = len(video_files)

        if total_files == 0:
            self.status_message.set("Nenhum arquivo MP4 encontrado na pasta de origem.")
            messagebox.showinfo("Info", "Nenhum arquivo MP4 encontrado para comprimir.")
            self.progress_var.set(0)
            return

        crf_value = self.quality_crf.get()
        preset_value = self.preset_var.get()

        for i, filename in enumerate(video_files):
            input_filepath = os.path.join(input_folder, filename)
            output_filename = f"compressed_{filename}"
            output_filepath = os.path.join(output_folder, output_filename)

            self.status_message.set(f"Comprimindo {filename} ({i+1}/{total_files})...")
            self.progress_var.set((i / total_files) * 100)

            command = [
                "ffmpeg",
                "-i", input_filepath,
                "-vf", "scale=-2:1080",
                "-crf", str(crf_value),
                "-preset", preset_value,
                "-c:v", "libx264",
                "-c:a", "aac",
                "-b:a", "192k",
                "-threads", "0",
                output_filepath
            ]

            try:
                startupinfo = None
                if os.name == "nt":  # Windows
                    startupinfo = subprocess.STARTUPINFO()
                    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW

                subprocess.run(command, check=True, capture_output=True, text=True, startupinfo=startupinfo)

            except subprocess.CalledProcessError as e:
                error_msg = f"Erro ao comprimir {filename}: {e.stderr}"
                self.status_message.set(error_msg)
                messagebox.showerror("Erro de Compressão", error_msg)
                self.progress_var.set(0)
                return
            except FileNotFoundError:
                error_msg = "FFmpeg não encontrado. Por favor, instale-o e adicione-o ao PATH do sistema."
                self.status_message.set(error_msg)
                messagebox.showerror("Erro", error_msg)
                self.progress_var.set(0)
                return
            except Exception as e:
                error_msg = f"Ocorreu um erro inesperado ao comprimir {filename}: {e}"
                self.status_message.set(error_msg)
                messagebox.showerror("Erro Inesperado", error_msg)
                self.progress_var.set(0)
                return

        self.progress_var.set(100)
        self.status_message.set("Compressão concluída para todos os vídeos!")
        messagebox.showinfo("Sucesso", "Todos os vídeos foram comprimidos com sucesso!")

if __name__ == "__main__":
    root = tk.Tk()
    app = MP4CompressorApp(root)
    root.mainloop()
