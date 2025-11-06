
import tkinter as tk
from tkinter import scrolledtext, messagebox
import datetime, os, base64, secrets, string
from textblob import TextBlob
import sounddevice as sd, wavio
from cryptography.fernet import Fernet

# ---------------- Password Generator ---------------- #
def generate_password(length=16):
    chars = string.ascii_letters + string.digits + "!@#$%^&*()-_=+"
    return ''.join(secrets.choice(chars) for _ in range(length))

# ---------------- Encryption Helpers ---------------- #
KEY_FILE = "key.key"
DATA_FILE = "encrypted_notes.bin"

def load_key():
    if not os.path.exists(KEY_FILE):
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as f: f.write(key)
    with open(KEY_FILE, "rb") as f:
        return f.read()

fernet = Fernet(load_key())

def encrypt_and_save(text):
    if not text.strip():
        return
    now = datetime.datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
    data = f"{now} {text}\n".encode()
    enc = fernet.encrypt(data)
    with open(DATA_FILE, "ab") as f:
        f.write(enc + b"\n")

def decrypt_all():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "rb") as f:
        lines = f.readlines()
    notes = []
    for enc in lines:
        enc = enc.strip()
        if enc:
            try:
                notes.append(fernet.decrypt(enc).decode())
            except Exception:
                continue
    return notes

# ---------------- Sentiment + Category ---------------- #
def analyze_text(note):
    blob = TextBlob(note)
    polarity = blob.sentiment.polarity
    mood = "😊 Positive" if polarity > 0.2 else "😐 Neutral" if polarity > -0.2 else "😔 Negative"
    categories = {
        "Work":["project","meeting","client","office"],
        "Personal":["home","family","shopping","buy"],
        "Ideas":["idea","dream","plan","goal"],
        "Study":["exam","assignment","class","study"]
    }
    cat = "General"
    for c, words in categories.items():
        if any(w in note.lower() for w in words): cat = c
    return mood, cat

# ---------------- Voice Recorder ---------------- #
def record_voice():
    duration = 5  # seconds
    fs = 44100
    messagebox.showinfo("Recording", "Recording voice for 5 seconds...")
    rec = sd.rec(int(duration*fs), samplerate=fs, channels=1)
    sd.wait()
    wavio.write("voice_note.wav", rec, fs, sampwidth=2)
    messagebox.showinfo("Saved", "Voice note saved as voice_note.wav")

# ---------------- GUI Setup ---------------- #
root = tk.Tk()
root.title("SmartChat+ Notes Assistant")
root.geometry("600x600")
root.configure(bg="#f6f0ff")

chat_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, font=("Segoe UI", 11), bg="#ffffff",
                                     fg="#333333", relief="flat", bd=0)
chat_box.pack(padx=20, pady=20, fill="both", expand=True)
chat_box.insert(tk.END, "✨ Welcome to SmartChat+ ✨\nType below or press 🎤 to speak.\n\n")
chat_box.config(state="disabled")

entry = tk.Entry(root, font=("Segoe UI", 12))
entry.pack(padx=20, pady=(0,10), fill="x")

# ---------------- Event Handlers ---------------- #
def send_message(event=None):
    msg = entry.get().strip()
    if not msg: return
    entry.delete(0, tk.END)
    chat_box.config(state="normal")
    chat_box.insert(tk.END, f"🧍‍♀️ You: {msg}\n")
    mood, cat = analyze_text(msg)
    chat_box.insert(tk.END, f"🤖 Bot: Category - {cat}, Mood - {mood}\n\n")
    chat_box.config(state="disabled")
    chat_box.see(tk.END)
    encrypt_and_save(f"({cat}) {msg}")

def show_notes():
    notes = decrypt_all()
    if not notes:
        messagebox.showinfo("Notes", "No saved notes yet.")
        return
    top = tk.Toplevel(root)
    top.title("Saved Notes")
    txt = scrolledtext.ScrolledText(top, wrap=tk.WORD, width=70, height=25)
    txt.pack(padx=10, pady=10)
    txt.insert(tk.END, "\n".join(notes))
    txt.config(state="disabled")

def show_password():
    pw = generate_password()
    messagebox.showinfo("Generated Password", pw)

# ---------------- Buttons ---------------- #
frame = tk.Frame(root, bg="#f6f0ff")
frame.pack()

tk.Button(frame, text="Send", command=send_message, bg="#d6b5f7", relief="flat",
          font=("Segoe UI", 10, "bold")).grid(row=0, column=0, padx=5)
tk.Button(frame, text="🎤", command=record_voice, bg="#d6b5f7", relief="flat",
          font=("Segoe UI", 10)).grid(row=0, column=1, padx=5)
tk.Button(frame, text="Show Notes", command=show_notes, bg="#d6b5f7",
          relief="flat", font=("Segoe UI", 10)).grid(row=0, column=2, padx=5)
tk.Button(frame, text="🔐 Generate Password", command=show_password,
          bg="#d6b5f7", relief="flat", font=("Segoe UI", 10)).grid(row=0, column=3, padx=5)

root.bind("<Return>", send_message)
root.mainloop()
