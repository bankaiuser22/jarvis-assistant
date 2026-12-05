# Jarvis Assistant

A Python voice assistant with AI chat and desktop automation.

## Features
- Voice commands with the wake word **"Jarvis"** (or `--text` mode, no mic needed)
- AI answers powered by Claude (Hinglish friendly)
- Open websites and apps, Google search, YouTube search, Wikipedia summaries
- Time and date, screenshots, voice notes saved to a file

## Setup

```bash
git clone https://github.com/<your-username>/jarvis-assistant.git
cd jarvis-assistant
python -m venv venv
venv\Scripts\activate        # Windows  (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your Anthropic API key:

```
ANTHROPIC_API_KEY=your_api_key_here
```

## Run

```bash
python main.py          # voice mode
python main.py --text   # typing mode
```

## Example commands
| Say | Does |
|---|---|
| Jarvis open youtube | Opens YouTube |
| Jarvis open notepad | Opens Notepad |
| Jarvis search python tutorials | Google search |
| Jarvis play lofi songs | YouTube results |
| Jarvis wikipedia Isaac Newton | 2-line summary |
| Jarvis note buy charger | Saves a note |
| Jarvis screenshot | Saves a screenshot |
| Jarvis (anything else) | Answered by AI |

## Customize
Edit the `SITES` and `APPS` dictionaries in `main.py` to add your own shortcuts.

## Troubleshooting
- `PyAudio` install fails: try `pip install pipwin` then `pipwin install pyaudio`, or use `--text` mode.
- Never commit your `.env` file (already in `.gitignore`).

## License
MIT
