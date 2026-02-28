# Tapo L900 Studio

Desktop application for controlling the TP-Link Tapo L900 LED strip from your PC. Run real-time effects, schedule power and automations, and manage the device from a single window.

![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

---

## Features

- **Studio control** — Hue, saturation, brightness; multiple built-in effects (static, breathing, pulse, strobe, color cycle, custom palettes).
- **Power & automations** — Toggle strip on/off; timer to turn on, turn off, or start the current effect at a set time.
- **Device management** — Reboot, factory reset, device info, and usage stats.
- **Themes** — Several app themes (True Black, Midnight Blue, Warm Sand, etc.).
- **Persistent config** — Email, password, and device IP stored locally (optional masking in Settings).

---

## Requirements

- **Python** 3.11+
- **Tapo L900** on the same network; Tapo account credentials.
- On the Tapo app, enable **Settings → Third Party Compatibility** if your firmware needs it.

---

## Installation

```bash
git clone https://github.com/devilGamer5802/Tapo-Led-Strip-Studio-L900.git
cd Tapo-Led-Strip-Studio-L900
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate   # macOS/Linux
pip install customtkinter Pillow tapo
```

---

## Usage

1. Run the app: `python main.py`
2. Open **Settings**, enter your Tapo account email, password, and the L900’s IP.
3. Click **Start Engine** in the sidebar, then use **Studio Control** to pick an effect and adjust color/speed.
4. Use **Power & Automations** for on/off and the timer; **Device Management** for reboot and info.

---

## Workflow

### App architecture

The app is built around a main window, an async engine that talks to the device, a hardware controller for power/commands, and a scheduler for timed actions.

```mermaid
flowchart TB
    subgraph UI["Application"]
        Main[TapoStudio Main Window]
        Home[Studio Control / Home]
        Power[Power & Automations]
        Device[Device Management]
        Settings[Settings]
        About[About]
        Main --> Home
        Main --> Power
        Main --> Device
        Main --> Settings
        Main --> About
    end

    subgraph Core["Core Services"]
        Engine[TapoEngine]
        Hardware[HardwareController]
        Scheduler[Scheduler]
    end

    Home --> Engine
    Power --> Hardware
    Power --> Scheduler
    Device --> Hardware
    Settings --> Engine
    Settings --> Hardware
    Main --> Engine
    Main --> Hardware
    Main --> Scheduler

    Engine --> |API calls| Tapo[Tapo L900 Device]
    Hardware --> |API calls| Tapo
    Scheduler --> |Trigger| Hardware
    Scheduler --> |Trigger| Engine
```

### Engine and effect loop

The engine runs in a background thread, keeps an event loop, and drives the current effect against the device.

```mermaid
sequenceDiagram
    participant UI
    participant Engine
    participant ApiClient
    participant Device

    UI->>Engine: start()
    Engine->>Engine: New asyncio event loop
    Engine->>ApiClient: Login(email, password)
    ApiClient->>Device: Connect
    Engine->>Device: on()
    Engine->>Engine: color_cache.reset()

    loop Every frame
        Engine->>Engine: Read ui_state (effect, HSV, speed, palette)
        Engine->>Engine: effect.run(device, state, color_cache)
        Engine->>Device: set_hue_saturation / set_brightness
        Device-->>Engine: OK
    end

    UI->>Engine: stop()
    Engine->>Engine: running = False
    Engine->>UI: on_stop_callback()
```

### Settings and engine lifecycle

```mermaid
flowchart LR
    A[Launch] --> B[Load config]
    B --> C[Settings screen]
    C --> D[Enter email / password / IP]
    D --> E[Apply Settings]
    E --> F[Save to JSON]
    F --> G[Start Engine]
    G --> H[Connect to L900]
    H --> I[Run effects]
    I --> J[Stop Engine]
    J --> A
```

---

## Project structure

```
Tapo-Led-Strip-Studio-L900/
├── main.py              # Entry point, UI shell, engine/hardware/scheduler wiring
├── engine.py             # Async effect loop, color cache, effect dispatch
├── L900.py               # Legacy/alternate entry (optional)
├── version.py            # App name, version, build
├── tapo_studio_config.json   # Saved credentials and theme (local)
├── effects/              # Effect implementations (static, breathing, pulse, etc.)
├── ui/
│   ├── frames/           # Home, Power, Device, Settings, About
│   ├── theme/            # Theme manager, icons
│   └── helpers.py        # Color conversion, naming
└── utils/                # config, hardware (Tapo API wrapper), scheduler
```

---

## Credits

This project uses the **Tapo** Python library for communication with TP-Link Tapo devices.

| | |
|---|---|
| **Library** | [tapo](https://pypi.org/project/tapo/) (PyPI) |
| **Author** | [Mihai Dinculescu](https://github.com/mihai-dinculescu) |
| **Repository** | [github.com/mihai-dinculescu/tapo](https://github.com/mihai-dinculescu/tapo) |
| **Description** | Unofficial Python (and Rust) API client for TP-Link Tapo smart devices. Supports bulbs, strips (including L900, L920, L930), plugs, and more. |
| **License** | MIT |

The Tapo library is not affiliated with TP-Link. Enable “Third Party Compatibility” in the Tapo app if required by your device firmware.

---

## License

MIT. See [LICENSE](LICENSE) in the repository.
