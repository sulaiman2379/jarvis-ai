import os
# ==============================
# JARVIS V1 — CORE BRAIN (RECOVERED)
# ==============================

# ---------- CONFIG ----------
USE_VOICE = False   # keep False in Termux

# ---------- STATE ----------
pending_action = None
pending_data = None
pending_type = None

# ---------- BASIC IO ----------
import speech_recognition as sr
import subprocess
import os
from gtts import gTTS
import os
import uuid

def speak(text):
    print(f"Jarvis: {text}")

    try:
        filename = f"voice_{uuid.uuid4()}.mp3"
        tts = gTTS(text=text, lang="en")
        tts.save(filename)

        os.system(f"termux-media-player play {filename}")

    except Exception as e:
        print("Voice error:", e)

def listen():
    if not USE_VOICE:
        return input("You: ")

    try:
        import glob
        import os
        import speech_recognition as sr
        import subprocess

        # Record audio (3 sec)
        subprocess.run(
            ["termux-microphone-record", "-l", "3"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

        # Find latest recording file
        files = glob.glob("/storage/emulated/0/TermuxAudioRecording_*.m4a")
        latest_file = max(files, key=os.path.getctime)

        # Convert to wav using ffmpeg
        wav_path = "/data/data/com.termux/files/home/temp.wav"
        os.system(f"ffmpeg -y -i '{latest_file}' '{wav_path}' >/dev/null 2>&1")

        # Speech recognition
        r = sr.Recognizer()
        with sr.AudioFile(wav_path) as source:
            audio = r.record(source)

        text = r.recognize_google(audio)
        print(f"You (voice): {text}")
        return text.lower()

    except Exception as e:
        print("Voice error:", e)
        return input("You: ")

def load_memory():
    try:
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_memory(memory):
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)

memory = load_memory()

# ---------- NORMALIZATION ----------
def normalize_command(command):
    command = command.lower().strip()

    fillers = [
        "please",
        "can you",
        "could you",
        "hey jarvis",
        "jarvis",
        "the"
    ]

    for f in fillers:
        command = command.replace(f, "")

    return " ".join(command.split())

# ---------- CLARIFICATION ----------
def ask_clarification(question, action, data=None, qtype="confirm"):
    global pending_action, pending_data, pending_type
    pending_action = action
    pending_data = data
    pending_type = qtype
    speak(question)

def handle_clarification_answer(command):
    global pending_action, pending_data, pending_type

    if pending_type == "confirm":

    # 🔥 USER GAVE NEW INFO INSTEAD OF YES/NO
        if "open" in command:
             speak("Got it.")
             pending_action(command)
             pending_action = None
             pending_data = None
             pending_type = None
             return True

        if command in ["yes", "y", "ok", "okay"]:
             speak("Okay, continuing.")
             pending_action(pending_data)
             pending_action = None
             pending_data = None
             pending_type = None
             return True

        if command in ["no", "n", "cancel"]:
             speak("Okay, cancelled.")
             pending_action = None
             pending_data = None
             pending_type = None
             return True

        speak("Please say yes or no.")
        return True
# -------------------------
# APP REGISTRY (V1)
# -------------------------

APPS = {
    "chrome": {
        "package": "com.android.chrome"
    },
    "youtube": {
        "package": "com.google.android.youtube"
    },
    "settings": {
        "package": "com.android.settings"
    }
}

# ---------- COMMAND HANDLERS ----------
def handle_help(cmd):
    speak("You can say things like open chrome, help, or exit.")

def handle_capabilities(cmd):
    speak("I can understand commands, respond, and learn actions.")

def handle_greeting(cmd):
    speak("Hello. I am ready.")

def handle_exit(cmd):
    speak("Goodbye.")
    exit(0)

def handle_open(command):
    app = command.replace("open", "").strip()

    if not app:
        speak("Which app should I open?")
        return

    if app in memory:
        package = memory[app]

        speak(f"Opening {app}")
        os.system(f"cmd package resolve-activity --brief {package} | tail -n 1 | xargs -I {{}} am start -n {{}}")
    else:
        speak("I don't know that app yet. Use learn app first.")
def handle_learn_done(cmd):
    speak("Learning completed.")

def handle_learn_package(cmd):
    speak("Package saved.")

def handle_fallback(cmd):
    if "open" in cmd:
        speak("I heard open, but I don't know which app.")
        return
    speak("I didn't understand that. Say help to see options.")
def handle_learn_app(cmd):
    speak("Tell me the app name.")
    app = listen().lower()

    speak("Tell me the package name.")
    package = listen().lower()

    memory[app] = package
    save_memory(memory)

    speak(f"I learned {app}.")
def handle_learn_package(cmd):
    speak("Package saved.")
# ---------- ALIASES ----------
ALIASES = {
    "help": [
        "help",
        "what can you do"
    ],
    "open": [
        "open",
        "open the",
        "please open"
    ],
    "exit": [
        "exit",
        "quit",
        "bye",
        "stop"
    ],
    "hello": [
        "hello",
        "hi",
        "hey"
    ]
}

def match_alias(command):
    for key, phrases in ALIASES.items():
        for p in phrases:
            if command.startswith(p):
                return key
    return None

# ---------- COMMAND MAP ----------
command_map = {

    # --- General ---
    "help": handle_help,
    "hello": handle_greeting,
    "hi": handle_greeting,

    # --- Open apps ---
    "open": handle_open,

    # --- Learning ---
    "learn app": handle_learn_app,
    "learn app done": handle_learn_done,
    "package is": handle_learn_package,

    # --- Exit ---
    "exit": handle_exit,
    "bye": handle_exit,
}

# ----------- MAIN LOOP -----------
import datetime

while True:
    query = listen()

    # --- Hello ---
    if "hello" in query:
        speak("Hello. I am ready.")

    # --- Time ---
    elif "time" in query:
        now = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The time is {now}")

    # --- Date ---
    elif "date" in query:
        today = datetime.datetime.now().strftime("%B %d, %Y")
        speak(f"Today is {today}")

    # --- Open Apps ---
    elif query.startswith("open "):
        app_name = query.replace("open ", "").strip()

        apps = {
            "chrome": "com.android.chrome",
            "youtube": "com.google.android.youtube",
            "calculator": "com.android.calculator2",
            "settings": "com.android.settings",
            "whatsapp": "com.whatsapp"
        }

        if app_name in apps:
            speak(f"Opening {app_name}")
            os.system(f"monkey -p {apps[app_name]} -c android.intent.category.LAUNCHER 1")
        else:
            speak("I don't know that app yet.")

    # --- Exit ---
    elif "bye" in query or "exit" in query:
        speak("Goodbye.")
        break

    # --- Fallback ---
    else:
        speak("I did not understand.")
