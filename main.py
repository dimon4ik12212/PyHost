import os
import re
import threading
import subprocess
import requests
import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class PyHostApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("PyHost — Local Server Manager")
        self.geometry("780x520")
        self.server_process = None

        self.label_title = ctk.CTkLabel(
            self, text="PyHost Server Manager", font=("Arial", 22, "bold")
        )
        self.label_title.pack(pady=10)

        self.frame_controls = ctk.CTkFrame(self)
        self.frame_controls.pack(pady=10, padx=20, fill="x")

        self.versions_var = ctk.StringVar(value="1.21.4")
        self.versions_menu = ctk.CTkOptionMenu(
            self.frame_controls,
            values=["1.21.4", "1.20.4", "1.19.4", "1.16.5"],
            variable=self.versions_var,
            width=110
        )
        self.versions_menu.pack(side="left", padx=8, pady=10)

        self.ram_var = ctk.StringVar(value="2GB")
        self.ram_menu = ctk.CTkOptionMenu(
            self.frame_controls,
            values=["1GB", "2GB", "3GB", "4GB", "6GB"],
            variable=self.ram_var,
            width=90
        )
        self.ram_menu.pack(side="left", padx=8, pady=10)

        self.playit_var = ctk.BooleanVar(value=True)
        self.playit_check = ctk.CTkCheckBox(
            self.frame_controls,
            text="Playit.gg",
            variable=self.playit_var,
            width=90
        )
        self.playit_check.pack(side="left", padx=8, pady=10)

        self.btn_start = ctk.CTkButton(
            self.frame_controls,
            text="Create and start",
            command=self.start_server_thread,
            fg_color="#28a745",
            hover_color="#218838"
        )
        self.btn_start.pack(side="left", padx=8, pady=10)

        self.btn_stop = ctk.CTkButton(
            self.frame_controls,
            text="Stop",
            command=self.stop_server,
            fg_color="#dc3545",
            hover_color="#c82333",
            state="disabled",
            width=80
        )
        self.btn_stop.pack(side="left", padx=8, pady=10)

        self.console_box = ctk.CTkTextbox(self, font=("Consolas", 12))
        self.console_box.pack(pady=10, padx=20, fill="both", expand=True)

        self.cmd_frame = ctk.CTkFrame(self)
        self.cmd_frame.pack(pady=10, padx=20, fill="x")

        self.cmd_entry = ctk.CTkEntry(
            self.cmd_frame, placeholder_text="Input a server command (e.g. op Nick)..."
        )
        self.cmd_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.cmd_entry.bind("<Return>", lambda event: self.send_command())

        self.btn_send = ctk.CTkButton(
            self.cmd_frame, text="Send", width=100, command=self.send_command
        )
        self.btn_send.pack(side="right")

    def log(self, text):
        clean_text = re.sub(r'\x1b\[[0-9;]*m', '', text)
        self.console_box.insert("end", clean_text + "\n")
        self.console_box.see("end")

    def get_papermc_url(self, version):
        base = "https://fill.papermc.io/v3/projects/paper/versions"
        api_url = f"{base}/{version}/builds"
        headers = {"User-Agent": "PyHost/1.0"}
        resp = requests.get(api_url, headers=headers).json()
        latest_build = next(iter(resp))
        return latest_build["downloads"]["server:default"]["url"]

    def start_server_thread(self):
        self.btn_start.configure(state="disabled")
        threading.Thread(target=self.setup_and_run, daemon=True).start()

    def setup_and_run(self):
        version = self.versions_var.get()
        ram = self.ram_var.get()
        java_ram = ram.replace("B", "")
        base_dir = os.path.dirname(os.path.abspath(__file__))
        folder = os.path.join(base_dir, "servers", f"paper_{version}")
        os.makedirs(folder, exist_ok=True)
        jar_path = os.path.join(folder, "server.jar")
        headers = {"User-Agent": "PyHost/1.0"}

        try:
            if not os.path.exists(jar_path):
                self.log(f"[PyHost] Searching for the latest build of PaperMC {version}...")
                url = self.get_papermc_url(version)
                self.log("[PyHost] Downloading the server kernel...")
                r = requests.get(url, headers=headers)
                with open(jar_path, "wb") as f:
                    f.write(r.content)
                self.log("[PyHost] Server kernel has been downloaded!")

            with open(os.path.join(folder, "eula.txt"), "w", encoding="utf-8") as f:
                f.write("eula=true\n")

            props_path = os.path.join(folder, "server.properties")
            if not os.path.exists(props_path):
                with open(props_path, "w", encoding="utf-8") as f:
                    f.write(
                        "online-mode=false\n"
                        "enforce-secure-profile=false\n"
                        "motd=Server hosted by PyHost\n"
                    )

            if self.playit_var.get():
                plugins_dir = os.path.join(folder, "plugins")
                os.makedirs(plugins_dir, exist_ok=True)
                playit_jar = os.path.join(plugins_dir, "playit-minecraft-plugin.jar")
                if not os.path.exists(playit_jar):
                    self.log("[PyHost] Downloading Playit.gg plugin...")
                    d = chr(46)
                    s = chr(47)
                    jar_url = f"https:{s}{s}github{d}com{s}playit-cloud{s}playit-minecraft-plugin{s}releases{s}latest{s}download{s}playit-minecraft-plugin{d}jar"
                    r_playit = requests.get(jar_url, headers=headers)
                    with open(playit_jar, "wb") as f:
                        f.write(r_playit.content)
                    r_playit = requests.get(jar_url, headers=headers)
                    with open(playit_jar, "wb") as f:
                        f.write(r_playit.content)
                    self.log("[PyHost] Playit.gg plugin installed!")

            self.log(f"[PyHost] Launching server ({ram} RAM)...")
            self.btn_stop.configure(state="normal")

            self.server_process = subprocess.Popen(
                ["java", f"-Xmx{java_ram}", "-jar", "server.jar", "nogui"],
                cwd=folder,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace"
            )

            for line in self.server_process.stdout:
                self.log(line.strip())

        except Exception as e:
            self.log(f"[Error] {e}")
        finally:
            self.log("[PyHost] Server has been stopped.")
            self.btn_start.configure(state="normal")
            self.btn_stop.configure(state="disabled")

    def send_command(self):
        cmd = self.cmd_entry.get().strip()
        if cmd and self.server_process and self.server_process.poll() is None:
            self.server_process.stdin.write(cmd + "\n")
            self.server_process.stdin.flush()
            self.log(f"> {cmd}")
            self.cmd_entry.delete(0, "end")

    def stop_server(self):
        if self.server_process and self.server_process.poll() is None:
            self.log("[PyHost] Sending command to stop...")
            self.server_process.stdin.write("stop\n")
            self.server_process.stdin.flush()


if __name__ == "__main__":
    app = PyHostApp()
    app.mainloop()