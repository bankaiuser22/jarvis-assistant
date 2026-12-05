"""Jarvis - voice + AI chat + desktop automation assistant. See README.md."""
import datetime
import os
import platform
import subprocess
import sys
import urllib.parse
import webbrowser

import anthropic
import pyautogui
import pyttsx3
import speech_recognition as sr
import wikipedia
from dotenv import load_dotenv

load_dotenv()  # loads ANTHROPIC_API_KEY from .env

WAKE_WORD = "jarvis"
MODEL = "claude-sonnet-5-5"
NOTES_FILE = "jarvis_notes.txt"
TEXT_MODE = "--text" in sys.argv

SITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "github": "https://github.com",
    "gmail": "https://mail.google.com",
    "whatsapp": "https://web.whatsapp.com",
    "chatgpt": "https://chatgpt.com",
}

SYSTEM = platform.system()  # "Darwin" = Mac, "Windows", "Linux"

if SYSTEM == "Darwin":  # Mac app names (as shown in Applications folder)
    APPS = {
        "safari": "Safari",
        "chrome": "Google Chrome",
        "calculator": "Calculator",
        "notes": "Notes",
        "terminal": "Terminal",
        "vs code": "Visual Studio Code",
        "music": "Music",
        "settings": "System Settings",
    }
elif SYSTEM == "Windows":
    APPS = {
        "notepad": "notepad",
        "calculator": "calc",
        "paint": "mspaint",
        "command prompt": "cmd",
    }
else:
    APPS = {"calculator": "gnome-calculator", "terminal": "gnome-terminal"}

engine = None
if SYSTEM != "Darwin":  # Mac uses the built-in `say` command instead
    engine = pyttsx3.init()
    engine.setProperty("rate", 175)
client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
history = []


def speak(text):
    print(f"Jarvis: {text}")
    if SYSTEM == "Darwin":
        subprocess.run(["say", text])
    else:
        engine.say(text)
        engine.runAndWait()


def listen():
    """Return what the user said (lowercase), or '' if nothing was understood."""
    if TEXT_MODE:
        return input("You: ").strip().lower()
    r = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=0.5)
            print("Listening...")
            audio = r.listen(source, timeout=6, phrase_time_limit=10)
        text = r.recognize_google(audio, language="en-IN").lower()
        print(f"You: {text}")
        return text
    except (sr.WaitTimeoutError, sr.UnknownValueError):
        return ""
    except Exception as e:
        print(f"[mic error: {e}]")
        return ""


def ask_ai(prompt):
    history.append({"role": "user", "content": prompt})
    del history[:-9]  # keep short memory; always starts with a user turn
    try:
        resp = client.messages.create(
            model=MODEL,
            max_tokens=300,
            system=(
                "You are Jarvis, a smart, concise voice assistant. "
                "Answer in 1-3 short sentences, no markdown. "
                "Reply in the same language the user speaks (Hinglish is fine)."
            ),
            messages=history,
        )
        text = resp.content[0].text
    except Exception as e:
        history.pop()
        return f"AI se connect nahi ho paya: {e}"
    history.append({"role": "assistant", "content": text})
    return text


def open_app(name):
    cmd = APPS.get(name)
    if not cmd:
        return False
    if SYSTEM == "Windows":
        os.startfile(cmd)
    elif SYSTEM == "Darwin":
        subprocess.Popen(["open", "-a", cmd])
    else:
        subprocess.Popen([cmd])
    return True


def handle(cmd):
    """Run a command. Returns False when Jarvis should quit."""
    if any(w in cmd for w in ("exit", "quit", "bye", "stop jarvis")):
        speak("Goodbye!")
        return False

    if "time" in cmd:
        speak(datetime.datetime.now().strftime("It is %I:%M %p"))

    elif "date" in cmd or "today" in cmd:
        speak(datetime.datetime.now().strftime("Today is %A, %d %B %Y"))

    elif cmd.startswith("open "):
        target = cmd[5:].strip()
        if target in SITES:
            webbrowser.open(SITES[target])
            speak(f"Opening {target}")
        elif open_app(target):
            speak(f"Opening {target}")
        else:
            speak(f"Mujhe {target} nahi mila. SITES ya APPS me add karo.")

    elif cmd.startswith("search "):
        q = urllib.parse.quote(cmd[7:])
        webbrowser.open(f"https://www.google.com/search?q={q}")
        speak("Searching Google")

    elif cmd.startswith("play "):
        q = urllib.parse.quote(cmd[5:])
        webbrowser.open(f"https://www.youtube.com/results?search_query={q}")
        speak("Opening YouTube results")

    elif cmd.startswith("wikipedia "):
        try:
            speak(wikipedia.summary(cmd[10:], sentences=2))
        except Exception:
            speak("Wikipedia pe kuch nahi mila")

    elif "screenshot" in cmd:
        name = datetime.datetime.now().strftime("screenshot_%Y%m%d_%H%M%S.png")
        pyautogui.screenshot().save(name)
        speak(f"Screenshot saved as {name}")

    elif cmd.startswith("note "):
        with open(NOTES_FILE, "a", encoding="utf-8") as f:
            f.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M} - {cmd[5:]}\n")
        speak("Note save ho gaya")

    elif "read my notes" in cmd or "read notes" in cmd:
        if os.path.exists(NOTES_FILE):
            with open(NOTES_FILE, encoding="utf-8") as f:
                lines = f.readlines()[-5:]
            speak("Last notes: " + " ".join(lines))
        else:
            speak("Abhi koi note nahi hai")

    else:
        speak(ask_ai(cmd))  # anything else goes to the AI

    return True


def main():
    speak("Jarvis online. Boliye.")
    while True:
        heard = listen()
        if not heard:
            continue
        if not TEXT_MODE:
            if WAKE_WORD not in heard:
                continue
            heard = heard.replace(WAKE_WORD, "").strip()
            if not heard:
                speak("Yes?")
                heard = listen()
                if not heard:
                    continue
        if not handle(heard):
            break


if __name__ == "__main__":
    main()
