# Enigma Simulator

An interactive Python and Pygame simulation of the WWII Enigma cipher machine with real-time visualization of rotor stepping, plugboard swaps, and the complete electrical signal path.

---

## Features

- **Real-Time Signal Path Visualization:** Traces each keystroke step by step across the machine—forward through the plugboard and rotors (green), through the reflector (yellow), and back out to the lampboard/keyboard output (red).
- **Historical Rotors & Reflectors:** Supports Enigma rotors `I`–`V` (with historical wiring and turnover notches, including double-stepping) and reflectors `A`, `B`, and `C`, plus a live `Key: AAA` indicator pill.
- **Interactive 10-Pair Plugboard (Steckerbrett):** Click letters directly in the Plugboard column to connect or unplug color-coded pairs—enforcing the historical **10-pair maximum** and preventing self-pairings or multi-letter loops—with a live `Pairs X/10` status pill (showing 10 cable slot indicators) and a **Clear** button.
- **Scrollable Message Bar:** Displays plaintext input and ciphertext output in a clipped header bar that auto-scrolls as you type and reveals a draggable horizontal scrollbar (with track-click and mouse-wheel support) for long messages.
- **In-App Reset & Configuration Locking:** Rotor, reflector, and plugboard controls lock automatically once typing begins to preserve cipher state; click **Reset** at any time to clear the message, unlock settings, and return the rotors to `AAA` without restarting.

---

## Prerequisites

- Python 3.8 or higher
- [Pygame](https://www.pygame.org/) (`pygame`)

---

## Setup & Run

1. **Clone the repository:**
   ```bash
   git clone https://github.com/justaguy1337/Enigma-Simulator.git
   cd Enigma-Simulator
   ```

2. **Install dependencies:**
   ```bash
   pip install pygame
   ```

3. **Launch the simulator:**
   ```bash
   python main.py
   ```
   *(Use `python3 main.py` on macOS/Linux if `python` points to Python 2.)*

---

## Web Deployment (Pygbag / GitHub Pages)

`main.py` uses an `asyncio` event loop so it runs both natively on desktop and in the browser via **Pygbag** (WebAssembly).

- **Test in browser locally** (stages `.py` files into `web_src/` so `venv/` is not bundled):
  ```bash
  pip install pygbag --upgrade
  mkdir -p web_src && cp *.py web_src/
  pygbag web_src
  ```
  Then open `http://localhost:8000`.
- **GitHub Pages (automated):** [.github/workflows/deploy-web.yml](.github/workflows/deploy-web.yml) automatically builds and deploys the web bundle whenever changes land on `main` (enable **Settings → Pages → Source: GitHub Actions** once in your repository settings).

---

## Controls & Usage

### 1. Configure the Machine (before typing)

| Control | Action |
| :--- | :--- |
| **Bottom-left dropdowns** | Select the **Reflector** (`A`, `B`, `C`) and **Left / Middle / Right Rotors** (`I`–`V`) |
| **Rotor `▲` / `▼` arrow buttons** | Click the arrow buttons above the Left, Middle, or Right rotor to step it forward or backward (shown in `Key: XXX`, default `AAA`) |
| **Click letters in Plugboard** | Click two unpaired letters to connect a cable (up to **10** pairs); click the same letter again to cancel, or click any paired letter to unplug it |
| **`Clear` button** | Remove all active plugboard pairs |
| **`Reset` button** | Clear the current message, unlock all controls, and reset the rotors back to `AAA` (preserving your plugboard pairs) |

> Default configuration on startup: Reflector `B`, Rotors `I - II - III` at `AAA`, and Plugboard pairs `PB`, `JL`, `MN`, `OU`.

### 2. Encrypt & Decrypt

- **Type `A–Z` letters** to encipher each character and observe the rotor stepping and signal path.
- **`Space`** inserts a space in both the input and output streams without advancing the rotors. Non-`A–Z` keys and modifier shortcuts are ignored.
- **Scroll long messages:** Once the message overflows the top display bar, drag the scrollbar thumb, click anywhere on the scrollbar track, or use the mouse wheel over the message box to review earlier text.
- **Decrypting:** Because the Enigma cipher is reciprocal, click **Reset** (or re-apply the exact same reflector, rotor selection, starting key, and plugboard pairs) and type the ciphertext to recover the original message.

---

## Project Structure

```text
Enigma-Simulator/
├── .github/
│   └── workflows/
│       └── deploy-web.yml  # GitHub Actions workflow to build & deploy via Pygbag
├── main.py          # Async Pygame event loop, UI controls, dropdowns, plugboard, reset & message-bar interaction
├── enigma.py        # Core Enigma machine logic, rotor double-stepping, and full signal path
├── rotor.py         # Rotor wiring, stepping, ring settings, and column rendering
├── reflector.py     # Reflector wiring and rendering
├── plugboard.py     # 10-pair plugboard mapping, validation, click handling, and color-coded rendering
├── keyboard.py      # Alphabet signal conversion and keyboard column rendering
├── draw.py          # Layout calculations, component titles, and colored signal-path lines
├── forbiddenKey.py  # Key filter list for non-letter Pygame key events
└── LICENSE          # MIT License
```

---

## Resources

- [Enigma Machine – Wikipedia](https://en.wikipedia.org/wiki/Enigma_machine)
- [Enigma Rotor Details – Wikipedia](https://en.wikipedia.org/wiki/Enigma_rotor_details)
- [How to Build an Enigma Machine Virtualisation in Python](https://medium.com/analytics-vidhya/how-to-build-an-enigma-machine-virtualisation-in-python-b5476a1fd922)

---

## License

This project is licensed under the [MIT License](LICENSE).
