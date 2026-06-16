# 🌐 Language Translator — CodeAlpha Internship Task 1

A feature-rich desktop Language Translator app built with Python as part of the CodeAlpha AI Internship program.

---

## 🎯 What This App Does

This is a fully functional desktop translation application that lets you translate text between 22 languages instantly. It goes beyond basic translation by adding voice input, text-to-speech, translation history, and a modern Google Translate-inspired UI with dark/light mode.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🌍 22 Languages | Translate between English, Tamil, Hindi, French, Spanish, Japanese, Arabic, German, Chinese, Portuguese, Russian, Korean, Italian, Turkish, Dutch, Greek, Bengali, Urdu, Malay, Swedish, Vietnamese, Thai |
| 🎤 Voice Input | Speak your text — it gets transcribed and translated automatically |
| 🔊 Text to Speech | Hear both the original and translated text spoken aloud |
| 🌙 Dark / Light Mode | Toggle between themes with one click |
| 📋 Translation History | Last 8 translations saved — click any to reload |
| ⎘ Copy Button | Copy translation output instantly |
| ⇄ Swap Languages | Swap source and target language in one click |
| 🔢 Character Counter | Live counter shows how much text you've typed |
| ⌨️ Keyboard Shortcut | Ctrl+Enter to translate without clicking |
| ⚡ Threading | UI never freezes during translation or speech |

---

## 🛠️ Tech Stack

- **Language:** Python 3.11
- **UI:** Tkinter (built into Python — no extra UI library needed)
- **Translation:** `deep-translator` (Google Translate engine, free tier)
- **Voice Input:** `SpeechRecognition` + Google Speech API
- **Text to Speech:** `gTTS` (Google Text-to-Speech)
- **Audio Playback:** `pygame`

---

## 📁 Project Structure

```
CodeAlpha_LanguageTranslator/
├── ui.py              # Main app — UI + all features
├── translater.py      # Translation logic (clean separation)
├── requirements.txt   # All dependencies
└── README.md          # This file
```

---

## ⚙️ How to Run

**Step 1 — Clone the repo**
```
git clone https://github.com/mukeshwaranstp-svg/CodeAlpha_LanguageTranslator.git
cd CodeAlpha_LanguageTranslator
```

**Step 2 — Install dependencies**
```
pip install -r requirements.txt
```

**Step 3 — Run the app**
```
python ui.py
```

> **Note:** Voice input requires a working microphone. Text-to-speech requires an internet connection.

---

## 📦 Requirements

```
deep-translator
SpeechRecognition
pyaudio
gTTS
pygame
```

---

## 🧠 What I Learned Building This

### Concepts learned from scratch:

**1. How APIs work**
Before this project, I didn't fully understand what an API was. I learned that an API is just a way for your program to talk to another program over the internet — like asking Google's translation engine a question and getting an answer back.

**2. Why free APIs aren't always free**
I tried Google Cloud Translation API, LibreTranslate, and MyMemory before settling on `deep-translator`. Each had different limitations — billing requirements, rate limiting, or key requirements. This taught me to always evaluate APIs before committing to them.

**3. HTTP requests — GET vs POST**
I learned the difference between GET (asking for data by sending params in the URL) and POST (sending data in the request body). LibreTranslate needed POST while MyMemory used GET.

**4. JSON responses**
Every API returns data in JSON format. I learned how to parse JSON responses and extract exactly the field I need — like `data["responseData"]["translatedText"]`.

**5. Tkinter UI — widgets and layout**
I learned how tkinter works from scratch — Label, Text, Button, OptionMenu, Frame, and how `pack()` places them on screen. I also learned that tkinter measures text box size in characters, not pixels.

**6. StringVar — why it exists**
Regular Python variables can't track what a user selects in a dropdown in real time. `tk.StringVar` is a special variable connected to the window that updates automatically when the user makes a selection.

**7. Threading — why UI freezes without it**
When you make an API call, Python waits for the response. During that wait, the whole window freezes. Threading runs the API call in a separate thread so the UI stays responsive.

**8. Separation of concerns**
Translation logic lives in `translater.py`. UI lives in `ui.py`. UI imports the function it needs. This makes code cleaner, easier to debug, and easier to change independently.

**9. .gitignore**
Learned why `__pycache__` and `.vscode/` folders should never be pushed to GitHub — they're machine-specific generated files that don't belong in a shared repo.

**10. Git branching — master vs main**
Hit a real-world Git problem: GitHub defaulted to `main` but my local repo used `master`. Learned how to sync branches using `git push origin master:main`.

---

## ❌ Mistakes Made & Fixed

| Mistake | What happened | Fix |
|---|---|---|
| Tried 3 APIs before finding one that works | Google Cloud needs billing, LibreTranslate needs API key, MyMemory rate limited us | Switched to `deep-translator` |
| Ran `--run` in terminal | Wrong command syntax | Correct command is `python ui.py` |
| `speak_input` function placed after `apply_theme()` | Function defined too late, button command failed | Moved function above `apply_theme()` |
| GitHub repo created with README already | Local and remote histories conflicted on push | Used `git pull --allow-unrelated-histories` then pushed |
| `langpair` format wrong in MyMemory | Got "QUERY LENGTH EXCEEDED" error | Correct format is `en|ta` with pipe separator |
| VS Code showing wrong Python interpreter | `import requests` showed as unresolved | Switched interpreter to Python 3.11 in VS Code |

---

## 👤 Author

**Mukeshwaran**
- GitHub: [@mukeshwaranstp-svg](https://github.com/mukeshwaranstp-svg)
- Internship: CodeAlpha AI Internship

---

## 📄 License

MIT License
