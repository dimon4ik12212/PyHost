# PyHost — Local Game Server Manager

**PyHost** is a modern desktop application built with Python and CustomTkinter that lets you create, configure, and launch local Minecraft servers in one click — complete with built-in **Playit.gg** tunneling so your friends can join from anywhere without port forwarding.

## Features!
- **One-Click PaperMC Setup:** Automatically fetches and downloads the latest **PaperMC** server builds via the official Fill v3 API.
- **Built-in Playit.gg Tunneling:** Toggle the `Playit.gg` checkbox to automatically install the tunnel plugin and get a public IP address for your friends.
- **Zero Manual Config:** Automatically accepts the Minecraft EULA and generates a ready-to-play `server.properties` file.
- **Custom RAM Allocation:** Easily choose between `1GB`, `2GB`, `3GB`, `4GB`, or `6GB` of memory before launching.
- **Live Clean Console:** Real-time server log viewer with ANSI color stripping and an integrated command input bar (`op`, `gamemode`, `stop`, etc.).

## 🛠 Prerequisites
- **Python 3.10+**
- **Java 21** (required to run modern Minecraft servers like `1.21.4`)

## Installation & Usage

1. **Clone the repository:**
   ```bash
   git clone https://github.com/dimon4ik12212/PyHost.git
   cd PyHost
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run PyHost:**
   ```bash
   python main.py
   ```

4. **Start playing:**
   - Select your desired **Minecraft version** and **RAM**.
   - Keep **Playit.gg** checked if you want a public address for friends (or uncheck it for local-only `localhost` play).
   - Click **Create and start** and wait for `Done!` in the console.
   - Always use the **Stop** button to safely save your world before closing the app.

## 📄 License
This project is open-source and available under the **MIT License**.
