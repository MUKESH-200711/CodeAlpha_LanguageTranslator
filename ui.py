import os
import tempfile
import tkinter as tk
import threading

import pygame
import speech_recognition as sr
from gtts import gTTS

from translater import translate

# ── Language list (20+ languages) ────────────────────────────────────────────
LANGUAGES = {
    "English": "en", "Tamil": "ta", "Hindi": "hi", "French": "fr",
    "Spanish": "es", "Japanese": "ja", "Arabic": "ar", "German": "de",
    "Chinese (Simplified)": "zh-CN", "Portuguese": "pt", "Russian": "ru",
    "Korean": "ko", "Italian": "it", "Turkish": "tr", "Dutch": "nl",
    "Greek": "el", "Bengali": "bn", "Urdu": "ur", "Malay": "ms",
    "Swedish": "sv", "Vietnamese": "vi", "Thai": "th",
}

# SpeechRecognition locale codes (Google Speech API)
SPEECH_LANG = {
    "en": "en-US", "ta": "ta-IN", "hi": "hi-IN", "fr": "fr-FR",
    "es": "es-ES", "ja": "ja-JP", "ar": "ar-SA", "de": "de-DE",
    "zh-CN": "zh-CN", "pt": "pt-PT", "ru": "ru-RU", "ko": "ko-KR",
    "it": "it-IT", "tr": "tr-TR", "nl": "nl-NL", "el": "el-GR",
    "bn": "bn-IN", "ur": "ur-PK", "ms": "ms-MY", "sv": "sv-SE",
    "vi": "vi-VN", "th": "th-TH",
}

# gTTS language codes
TTS_LANG = {"zh-CN": "zh-cn"}


def tts_lang_code(code):
    return TTS_LANG.get(code, code.split("-")[0])

# ── Color themes ─────────────────────────────────────────────────────────────
THEMES = {
    "light": {
        "bg": "#ffffff", "surface": "#f8f9fa", "border": "#dadce0",
        "primary": "#1a73e8", "primary_hover": "#1557b0", "primary_text": "#ffffff",
        "text": "#202124", "text_secondary": "#5f6368", "input_bg": "#ffffff",
        "header_bg": "#ffffff", "swap_bg": "#e8f0fe", "swap_fg": "#1a73e8",
        "history_bg": "#f8f9fa", "history_item": "#ffffff", "history_border": "#e0e0e0",
        "copy_bg": "#f1f3f4", "copy_fg": "#5f6368", "mic_bg": "#f1f3f4", "mic_fg": "#5f6368",
        "speak_bg": "#e8f0fe", "speak_fg": "#1a73e8", "speak_hover": "#d2e3fc",
    },
    "dark": {
        "bg": "#1e1e2e", "surface": "#27273a", "border": "#3d3d5c",
        "primary": "#4f9ef8", "primary_hover": "#3a7fd4", "primary_text": "#ffffff",
        "text": "#e2e2e6", "text_secondary": "#9999b8", "input_bg": "#27273a",
        "header_bg": "#181825", "swap_bg": "#2d3a55", "swap_fg": "#4f9ef8",
        "history_bg": "#1a1a2e", "history_item": "#27273a", "history_border": "#3d3d5c",
        "copy_bg": "#2d2d44", "copy_fg": "#9999b8", "mic_bg": "#2d2d44", "mic_fg": "#9999b8",
        "speak_bg": "#2d3a55", "speak_fg": "#4f9ef8", "speak_hover": "#3d5a80",
    },
}

history = []
current_theme = "light"
listening = False
speaking = False

# ── App window ───────────────────────────────────────────────────────────────
root = tk.Tk()
root.title("Language Translator")
root.geometry("900x680")
root.resizable(True, True)
root.minsize(700, 560)


def apply_theme():
    t = THEMES[current_theme]
    root.configure(bg=t["bg"])

    header_frame.configure(bg=t["header_bg"])
    title_label.configure(bg=t["header_bg"], fg=t["primary"])
    theme_btn.configure(bg=t["header_bg"], fg=t["text_secondary"],
                        activebackground=t["header_bg"], activeforeground=t["primary"])
    sep.configure(bg=t["border"])

    content.configure(bg=t["bg"])
    main_frame.configure(bg=t["bg"])
    lang_bar.configure(bg=t["bg"])

    for lbl in lang_labels:
        lbl.configure(bg=t["bg"], fg=t["text_secondary"])

    source_menu.configure(bg=t["input_bg"], fg=t["text"],
                          activebackground=t["primary"], activeforeground=t["primary_text"],
                          highlightbackground=t["border"])
    target_menu.configure(bg=t["input_bg"], fg=t["text"],
                          activebackground=t["primary"], activeforeground=t["primary_text"],
                          highlightbackground=t["border"])
    source_dd["menu"].configure(bg=t["input_bg"], fg=t["text"])
    target_dd["menu"].configure(bg=t["input_bg"], fg=t["text"])

    swap_btn.configure(bg=t["swap_bg"], fg=t["swap_fg"],
                       activebackground=t["primary"], activeforeground=t["primary_text"])

    text_area.configure(bg=t["bg"])
    input_section.configure(bg=t["bg"])
    output_section.configure(bg=t["bg"])
    src_header.configure(bg=t["bg"])
    input_title.configure(bg=t["bg"], fg=t["text_secondary"])
    tgt_header.configure(bg=t["bg"])
    output_title.configure(bg=t["bg"], fg=t["text_secondary"])
    speak_btn.configure(bg=t["speak_bg"], fg=t["speak_fg"],
                        activebackground=t["speak_hover"], activeforeground=t["speak_fg"])
    copy_btn.configure(bg=t["copy_bg"], fg=t["copy_fg"], activebackground=t["border"])
    divider.configure(bg=t["border"])

    for panel, box in [(src_panel, input_box), (tgt_panel, output_box)]:
        panel.configure(bg=t["surface"], highlightbackground=t["border"])
        box.configure(bg=t["input_bg"], fg=t["text"],
                      insertbackground=t["text"], selectbackground=t["primary"])

    src_bottom.configure(bg=t["surface"])
    char_count_lbl.configure(bg=t["surface"], fg=t["text_secondary"])
    mic_btn.configure(bg=t["mic_bg"], fg=t["mic_fg"],
                      activebackground=t["border"])

    tgt_bottom.configure(bg=t["surface"])
    speak_hint.configure(bg=t["surface"], fg=t["text_secondary"])

    translate_row.configure(bg=t["bg"])
    translate_btn.configure(bg=t["primary"], fg=t["primary_text"],
                            activebackground=t["primary_hover"],
                            activeforeground=t["primary_text"])
    status_lbl.configure(bg=t["bg"], fg=t["text_secondary"])

    history_frame.configure(bg=t["history_bg"])
    hist_top.configure(bg=t["history_bg"])
    history_title.configure(bg=t["history_bg"], fg=t["text_secondary"])
    clear_btn.configure(bg=t["history_bg"], fg=t["text_secondary"],
                        activebackground=t["history_bg"])
    history_list.configure(bg=t["history_bg"])
    for widget in history_list.winfo_children():
        widget.configure(bg=t["history_item"], fg=t["text"])
        for child in widget.winfo_children():
            if isinstance(child, tk.Label):
                if child.cget("font")[1] == 7:
                    child.configure(bg=t["history_item"], fg=t["text_secondary"])
                else:
                    child.configure(bg=t["history_item"], fg=t["text"])


def toggle_theme():
    global current_theme
    current_theme = "dark" if current_theme == "light" else "light"
    icon = "☀️" if current_theme == "dark" else "🌙"
    theme_btn.configure(text=icon)
    apply_theme()


def swap_languages():
    src = source_var.get()
    tgt = target_var.get()
    source_var.set(tgt)
    target_var.set(src)


# ── Header ───────────────────────────────────────────────────────────────────
header_frame = tk.Frame(root, height=56)
header_frame.pack(fill="x", side="top")
header_frame.pack_propagate(False)

title_label = tk.Label(header_frame, text="🌐  Language Translator",
                       font=("Segoe UI", 16, "bold"))
title_label.pack(side="left", padx=20, pady=12)

theme_btn = tk.Button(header_frame, text="🌙", font=("Segoe UI", 14),
                      bd=0, cursor="hand2", command=toggle_theme,
                      relief="flat", padx=8)
theme_btn.pack(side="right", padx=16, pady=10)

sep = tk.Frame(root, height=1)
sep.pack(fill="x")

# ── Main content ─────────────────────────────────────────────────────────────
content = tk.Frame(root)
content.pack(fill="both", expand=True)

main_frame = tk.Frame(content)
main_frame.pack(side="left", fill="both", expand=True, padx=20, pady=16)

lang_bar = tk.Frame(main_frame)
lang_bar.pack(fill="x", pady=(0, 12))

lang_labels = []

src_lbl = tk.Label(lang_bar, text="From", font=("Segoe UI", 9))
src_lbl.pack(side="left")
lang_labels.append(src_lbl)

source_var = tk.StringVar(value="English")
source_menu = tk.OptionMenu(lang_bar, source_var, *LANGUAGES.keys())
source_menu.configure(font=("Segoe UI", 10), bd=0, relief="flat",
                      padx=8, pady=4, cursor="hand2")
source_menu.pack(side="left", padx=(4, 0))

swap_btn = tk.Button(lang_bar, text="⇄", font=("Segoe UI", 13, "bold"),
                     bd=0, relief="flat", cursor="hand2", padx=10, pady=2,
                     command=swap_languages)
swap_btn.pack(side="left", padx=12)

tgt_lbl = tk.Label(lang_bar, text="To", font=("Segoe UI", 9))
tgt_lbl.pack(side="left")
lang_labels.append(tgt_lbl)

target_var = tk.StringVar(value="Tamil")
target_menu = tk.OptionMenu(lang_bar, target_var, *LANGUAGES.keys())
target_menu.configure(font=("Segoe UI", 10), bd=0, relief="flat",
                      padx=8, pady=4, cursor="hand2")
target_menu.pack(side="left", padx=(4, 0))

source_dd = source_menu
target_dd = target_menu

text_area = tk.Frame(main_frame)
text_area.pack(fill="both", expand=True)

# ── Input section ────────────────────────────────────────────────────────────
input_section = tk.Frame(text_area)
input_section.pack(fill="both", expand=True)

src_header = tk.Frame(input_section)
src_header.pack(fill="x", pady=(0, 6))

input_title = tk.Label(src_header, text="Input", font=("Segoe UI", 10, "bold"))
input_title.pack(side="left")

src_panel = tk.Frame(input_section, highlightthickness=1)
src_panel.pack(fill="both", expand=True)

input_box = tk.Text(src_panel, font=("Segoe UI", 13), wrap="word",
                    bd=0, padx=12, pady=10, relief="flat", height=8)
input_box.pack(fill="both", expand=True)

src_bottom = tk.Frame(src_panel)
src_bottom.pack(fill="x", padx=8, pady=4)

mic_btn = tk.Button(src_bottom, text="🎤", font=("Segoe UI", 12),
                    bd=0, relief="flat", cursor="hand2", padx=6)
mic_btn.pack(side="left")

speak_input_btn = tk.Button(src_bottom, text="🔊", font=("Segoe UI", 12),
                            bd=0, relief="flat", cursor="hand2", padx=6)
speak_input_btn.pack(side="left", padx=(4, 0))

char_count_lbl = tk.Label(src_bottom, text="0 / 500", font=("Segoe UI", 8))
char_count_lbl.pack(side="right")


def update_char_count(event=None):
    text = input_box.get("1.0", "end-1c")
    char_count_lbl.configure(text=f"{len(text)} / 500")


input_box.bind("<KeyRelease>", update_char_count)

# ── Translate button (between input and output) ──────────────────────────────
translate_row = tk.Frame(text_area)
translate_row.pack(fill="x", pady=14)

translate_btn = tk.Button(translate_row, text="Translate",
                          font=("Segoe UI", 11, "bold"),
                          bd=0, relief="flat", cursor="hand2",
                          padx=32, pady=8)
translate_btn.pack(side="left")

status_lbl = tk.Label(translate_row, text="", font=("Segoe UI", 9))
status_lbl.pack(side="left", padx=12)

divider = tk.Frame(text_area, height=1)
divider.pack(fill="x", pady=(0, 14))

# ── Output section ───────────────────────────────────────────────────────────
output_section = tk.Frame(text_area)
output_section.pack(fill="both", expand=True)

tgt_header = tk.Frame(output_section)
tgt_header.pack(fill="x", pady=(0, 6))

output_title = tk.Label(tgt_header, text="Output", font=("Segoe UI", 10, "bold"))
output_title.pack(side="left")

copy_btn = tk.Button(tgt_header, text="⎘ Copy", font=("Segoe UI", 9),
                     bd=0, relief="flat", cursor="hand2", padx=8, pady=4)
copy_btn.pack(side="right")

speak_btn = tk.Button(tgt_header, text="🔊  Listen", font=("Segoe UI", 10, "bold"),
                      bd=0, relief="flat", cursor="hand2", padx=12, pady=4)
speak_btn.pack(side="right", padx=(0, 8))

tgt_panel = tk.Frame(output_section, highlightthickness=1)
tgt_panel.pack(fill="both", expand=True)

output_box = tk.Text(tgt_panel, font=("Segoe UI", 13), wrap="word",
                     bd=0, padx=12, pady=10, relief="flat", state="disabled", height=8)
output_box.pack(fill="both", expand=True)

tgt_bottom = tk.Frame(tgt_panel)
tgt_bottom.pack(fill="x", padx=8, pady=4)

speak_hint = tk.Label(tgt_bottom, text="Click 🔊 to hear translation",
                      font=("Segoe UI", 8))
speak_hint.pack(side="left")


def speak_translation():
    global speaking
    if speaking:
        return

    text = output_box.get("1.0", "end-1c").strip()
    if not text:
        status_lbl.configure(text="⚠ No translation to speak.")
        return

    tgt_code = LANGUAGES[target_var.get()]
    lang = tts_lang_code(tgt_code)

    def run():
        global speaking
        speaking = True
        tmp_path = None
        try:
            root.after(0, lambda: status_lbl.configure(text="Speaking..."))
            root.after(0, lambda: speak_btn.configure(state="disabled"))

            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
                tmp_path = f.name
            gTTS(text=text, lang=lang).save(tmp_path)

            if not pygame.mixer.get_init():
                pygame.mixer.init()
            pygame.mixer.music.load(tmp_path)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.wait(100)

            root.after(0, lambda: status_lbl.configure(text=""))
        except Exception as e:
            root.after(0, lambda: status_lbl.configure(text=f"Speech error: {e}"))
        finally:
            speaking = False
            if tmp_path and os.path.exists(tmp_path):
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass
            root.after(0, lambda: speak_btn.configure(state="normal"))

    threading.Thread(target=run, daemon=True).start()


def copy_translation():
    text = output_box.get("1.0", "end-1c")
    if text:
        root.clipboard_clear()
        root.clipboard_append(text)
        copy_btn.configure(text="✓ Copied")
        root.after(1500, lambda: copy_btn.configure(text="⎘ Copy"))


speak_btn.configure(command=speak_translation)
copy_btn.configure(command=copy_translation)

# ── History sidebar ──────────────────────────────────────────────────────────
history_frame = tk.Frame(content, width=220)
history_frame.pack(side="right", fill="y", padx=(0, 16), pady=16)
history_frame.pack_propagate(False)

hist_top = tk.Frame(history_frame)
hist_top.pack(fill="x", pady=(0, 6))

history_title = tk.Label(hist_top, text="History", font=("Segoe UI", 10, "bold"))
history_title.pack(side="left")


def clear_history():
    history.clear()
    for w in history_list.winfo_children():
        w.destroy()


clear_btn = tk.Button(hist_top, text="Clear", font=("Segoe UI", 8),
                      bd=0, relief="flat", cursor="hand2", command=clear_history)
clear_btn.pack(side="right")

history_list = tk.Frame(history_frame)
history_list.pack(fill="both", expand=True)


def add_history(src_text, result, src_lang, tgt_lang):
    history.insert(0, (src_text, result, src_lang, tgt_lang))
    for w in history_list.winfo_children():
        w.destroy()
    t = THEMES[current_theme]
    for src_t, res_t, sl, tl in history[:8]:
        item = tk.Frame(history_list, pady=6, padx=8,
                        highlightthickness=1,
                        highlightbackground=t["history_border"])
        item.configure(bg=t["history_item"])
        item.pack(fill="x", pady=3)
        preview = src_t[:28] + "…" if len(src_t) > 28 else src_t
        lbl = tk.Label(item, text=preview, font=("Segoe UI", 9),
                       wraplength=180, justify="left",
                       bg=t["history_item"], fg=t["text"])
        lbl.pack(anchor="w")
        lang_info = tk.Label(item, text=f"{sl} → {tl}", font=("Segoe UI", 7),
                             bg=t["history_item"], fg=t["text_secondary"])
        lang_info.pack(anchor="w")

        def on_click(s=src_t, r=res_t):
            input_box.delete("1.0", "end")
            input_box.insert("1.0", s)
            update_char_count()
            output_box.configure(state="normal")
            output_box.delete("1.0", "end")
            output_box.insert("1.0", r)
            output_box.configure(state="disabled")

        item.bind("<Button-1>", lambda e, s=src_t, r=res_t: on_click(s, r))
        lbl.bind("<Button-1>", lambda e, s=src_t, r=res_t: on_click(s, r))


def on_translate():
    text = input_box.get("1.0", "end-1c").strip()
    if not text:
        status_lbl.configure(text="⚠ Please enter text to translate.")
        return

    src_name = source_var.get()
    tgt_name = target_var.get()
    src_code = LANGUAGES[src_name]
    tgt_code = LANGUAGES[tgt_name]

    status_lbl.configure(text="Translating…")
    translate_btn.configure(state="disabled")
    mic_btn.configure(state="disabled")

    def run():
        try:
            result = translate(text, src_code, tgt_code)

            def update_ui():
                output_box.configure(state="normal")
                output_box.delete("1.0", "end")
                output_box.insert("1.0", result)
                output_box.configure(state="disabled")
                add_history(text, result, src_name, tgt_name)
                status_lbl.configure(text="✓ Done")

            root.after(0, update_ui)
        except Exception as e:
            root.after(0, lambda: status_lbl.configure(text=f"Error: {e}"))
        finally:
            def reset_buttons():
                translate_btn.configure(state="normal")
                mic_btn.configure(state="normal")

            root.after(0, reset_buttons)

    threading.Thread(target=run, daemon=True).start()


def on_voice_input():
    global listening
    if listening:
        return
    listening = True

    def run():
        try:
            root.after(0, lambda: status_lbl.configure(text="Listening..."))
            root.after(0, lambda: mic_btn.configure(state="disabled"))

            recognizer = sr.Recognizer()
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(source, timeout=8, phrase_time_limit=20)

            src_code = LANGUAGES[source_var.get()]
            speech_lang = SPEECH_LANG.get(src_code, src_code)
            text = recognizer.recognize_google(audio, language=speech_lang)

            def on_success():
                global listening
                input_box.delete("1.0", "end")
                input_box.insert("1.0", text)
                update_char_count()
                listening = False
                mic_btn.configure(state="normal")
                on_translate()

            root.after(0, on_success)

        except sr.WaitTimeoutError:
            root.after(0, _voice_error, "⚠ No speech detected.")
        except sr.UnknownValueError:
            root.after(0, _voice_error, "⚠ Could not understand audio.")
        except sr.RequestError as e:
            root.after(0, _voice_error, f"Speech API error: {e}")
        except OSError:
            root.after(0, _voice_error,
                       "Microphone not found. Install PyAudio: pip install pyaudio")
        except Exception as e:
            root.after(0, _voice_error, f"Error: {e}")

    threading.Thread(target=run, daemon=True).start()


def _voice_error(message):
    global listening
    listening = False
    status_lbl.configure(text=message)
    mic_btn.configure(state="normal")


mic_btn.configure(command=on_voice_input)
translate_btn.configure(command=on_translate)
root.bind("<Control-Return>", lambda e: on_translate())
def speak_input():
    text = input_box.get("1.0", "end-1c").strip()
    if not text:
        status_lbl.configure(text="⚠ Nothing to speak.")
        return
    src_code = LANGUAGES[source_var.get()]
    lang = tts_lang_code(src_code)

    def run():
        tmp_path = None
        try:
            root.after(0, lambda: status_lbl.configure(text="Speaking input..."))
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
                tmp_path = f.name
            gTTS(text=text, lang=lang).save(tmp_path)
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            pygame.mixer.music.load(tmp_path)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.wait(100)
            root.after(0, lambda: status_lbl.configure(text=""))
        except Exception as e:
            root.after(0, lambda: status_lbl.configure(text=f"Speech error: {e}"))
        finally:
            if tmp_path and os.path.exists(tmp_path):
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass

    threading.Thread(target=run, daemon=True).start()

def speak_input():
    text = input_box.get("1.0", "end-1c").strip()
    if not text:
        status_lbl.configure(text="⚠ Nothing to speak.")
        return
    src_code = LANGUAGES[source_var.get()]
    lang = tts_lang_code(src_code)

    def run():
        tmp_path = None
        try:
            root.after(0, lambda: status_lbl.configure(text="Speaking input..."))
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
                tmp_path = f.name
            gTTS(text=text, lang=lang).save(tmp_path)
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            pygame.mixer.music.load(tmp_path)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.wait(100)
            root.after(0, lambda: status_lbl.configure(text=""))
        except Exception as e:
            root.after(0, lambda: status_lbl.configure(text=f"Speech error: {e}"))
        finally:
            if tmp_path and os.path.exists(tmp_path):
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass

    threading.Thread(target=run, daemon=True).start()

speak_input_btn.configure(command=speak_input)
apply_theme()
root.mainloop()
