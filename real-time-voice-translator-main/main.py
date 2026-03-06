import os
import threading
import tkinter as tk
from tkinter import ttk
import speech_recognition as sr
from gtts import gTTS
from playsound import playsound
from deep_translator import GoogleTranslator
import time

class VoiceTranslatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Voice Translator Pro v3.0")
        self.root.geometry("1100x850")
        
        # Professional "Minimalist Light" Color Palette
        self.colors = {
            "bg": "#F8FAFC",          # Very Light Slate / Snow
            "card_bg": "#FFFFFF",     # Pure White for cards
            "text": "#1E293B",        # Deep Slate (Dark)
            "sub_text": "#64748B",    # Muted Slate
            "accent": "#6366F1",      # Modern Indigo
            "stop": "#F43F5E",        # Soft Rose Red
            "accent_blue": "#0EA5E9", # Sky Blue
            "button": "#E2E8F0",      # Light Slate button
            "button_hover": "#CBD5E1",
            "input_bg": "#F8FAFC",    # Match background for inputs
            "border": "#E2E8F0"       # Soft border
        }
        
        self.root.configure(bg=self.colors["bg"])
        self.keep_running = False
        self.setup_ui()
        self.load_icon()

    def load_icon(self):
        try:
            BASE_DIR = os.path.dirname(os.path.abspath(__file__))
            icon_path = os.path.join(BASE_DIR, "icon.png")
            if os.path.exists(icon_path):
                self.icon = tk.PhotoImage(file=icon_path)
                self.root.iconphoto(False, self.icon)
        except:
            pass

    def setup_ui(self):
        # Create Main Canvas and Scrollbar for Scrolling Support
        self.main_container = tk.Frame(self.root, bg=self.colors["bg"])
        self.main_container.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(self.main_container, bg=self.colors["bg"], highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.main_container, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=self.colors["bg"])

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas_frame = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        
        def configure_canvas(event):
            self.canvas.itemconfig(self.canvas_frame, width=event.width)
        self.canvas.bind("<Configure>", configure_canvas)

        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # Mousewheel Scrolling Support
        def on_mousewheel(event):
            self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        self.canvas.bind_all("<MouseWheel>", on_mousewheel)

        # Header Section
        self.header_frame = tk.Frame(self.scrollable_frame, bg=self.colors["bg"], pady=30)
        self.header_frame.pack(fill="x", padx=40)
        
        title_label = tk.Label(self.header_frame, text="TRANSLATE.", fg=self.colors["accent_blue"], 
                             bg=self.colors["bg"], font=("Inter", 28, "bold"))
        title_label.pack(side="left")
        
        self.status_label = tk.Label(self.header_frame, text="● READY", fg=self.colors["sub_text"], 
                                   bg=self.colors["bg"], font=("Inter", 12, "bold"))
        self.status_label.pack(side="right", pady=10)

        # Control Section
        self.controls = tk.Frame(self.scrollable_frame, bg=self.colors["bg"], pady=10)
        self.controls.pack(fill="x", padx=40)

        self.btn_run = tk.Button(self.controls, text="▶ START LISTENING", command=self.run_translator, 
                                bg=self.colors["accent"], fg="#FFFFFF", font=("Inter", 13, "bold"), 
                                border=0, padx=40, pady=18, activebackground="#059669", 
                                cursor="hand2", relief="flat")
        self.btn_run.pack(side="left", expand=True, fill="x", padx=(0, 10))

        self.btn_stop = tk.Button(self.controls, text="⏹ STOP SESSION", command=self.kill_execution, 
                                 bg=self.colors["stop"], fg="#FFFFFF", font=("Inter", 13, "bold"), 
                                 border=0, padx=40, pady=18, activebackground="#DC2626", 
                                 cursor="hand2", relief="flat")
        self.btn_stop.pack(side="left", expand=True, fill="x", padx=(10, 0))

        # Language Card
        self.lang_card = tk.Frame(self.scrollable_frame, bg=self.colors["card_bg"], padx=30, pady=25, 
                               highlightbackground=self.colors["border"], highlightthickness=1)
        self.lang_card.pack(fill="x", padx=40, pady=25)

        lang_container = tk.Frame(self.lang_card, bg=self.colors["card_bg"])
        lang_container.pack(expand=True)

        self.language_codes = {
            "English": "en", "Hindi": "hi", "Marathi": "mr", "Bengali": "bn", "Spanish": "es",
            "Chinese": "zh-CN", "Russian": "ru", "Japanese": "ja",
            "Korean": "ko", "German": "de", "French": "fr", "Tamil": "ta",
            "Telugu": "te", "Kannada": "kn", "Gujarati": "gu", "Punjabi": "pa"
        }
        self.language_names = sorted(list(self.language_codes.keys()))

        style = ttk.Style()
        style.theme_use('clam') # Use 'clam' as a base for better styling options
        style.configure("TCombobox", fieldbackground=self.colors["bg"], background=self.colors["button"], 
                        foreground=self.colors["text"], darkcolor=self.colors["bg"], lightcolor=self.colors["bg"])

        tk.Label(lang_container, text="INPUT LANGUAGE", bg=self.colors["card_bg"], fg=self.colors["sub_text"], 
                 font=("Inter", 10, "bold")).grid(row=0, column=0, sticky="w", padx=10)
        self.input_lang_combo = ttk.Combobox(lang_container, values=self.language_names, width=20, font=("Inter", 11))
        self.input_lang_combo.set("Hindi")
        self.input_lang_combo.grid(row=1, column=0, padx=10, pady=5)

        tk.Label(lang_container, text="→", bg=self.colors["card_bg"], fg=self.colors["accent_blue"], 
                 font=("Inter", 24)).grid(row=0, column=1, rowspan=2, padx=30)

        tk.Label(lang_container, text="TRANSLATE TO", bg=self.colors["card_bg"], fg=self.colors["sub_text"], 
                 font=("Inter", 10, "bold")).grid(row=0, column=2, sticky="w", padx=10)
        self.output_lang_combo = ttk.Combobox(lang_container, values=self.language_names, width=20, font=("Inter", 11))
        self.output_lang_combo.set("English")
        self.output_lang_combo.grid(row=1, column=2, padx=10, pady=5)

        # Workspace
        self.workspace = tk.Frame(self.scrollable_frame, bg=self.colors["bg"])
        self.workspace.pack(fill="both", expand=True, padx=40)
        
        # Left Text Panel (Recognized)
        self.rec_frame = tk.Frame(self.workspace, bg=self.colors["bg"])
        self.rec_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        tk.Label(self.rec_frame, text="RECOGNIZED VOICE", bg=self.colors["bg"], 
                 fg=self.colors["accent_blue"], font=("Inter", 10, "bold")).pack(anchor="w", pady=(0, 10))
        
        self.input_text = tk.Text(self.rec_frame, height=8, bg=self.colors["input_bg"], fg=self.colors["text"], 
                                font=("Inter", 13), borderwidth=1, relief="flat", padx=20, pady=20, 
                                highlightbackground=self.colors["border"], highlightthickness=1,
                                insertbackground=self.colors["text"])
        self.input_text.pack(fill="both", expand=True)

        # Right Text Panel (Translated)
        self.trans_frame = tk.Frame(self.workspace, bg=self.colors["bg"])
        self.trans_frame.pack(side="left", fill="both", expand=True, padx=(10, 0))
        
        tk.Label(self.trans_frame, text="TRANSLATED TEXT", bg=self.colors["bg"], 
                 fg=self.colors["accent"], font=("Inter", 10, "bold")).pack(anchor="w", pady=(0, 10))
        
        self.output_text = tk.Text(self.trans_frame, height=8, bg=self.colors["input_bg"], fg=self.colors["text"], 
                                 font=("Inter", 13), borderwidth=1, relief="flat", padx=20, pady=20, 
                                 highlightbackground=self.colors["border"], highlightthickness=1,
                                 insertbackground=self.colors["text"])
        self.output_text.pack(fill="both", expand=True)

        # Quick Actions Bar
        self.actions_bar = tk.Frame(self.scrollable_frame, bg=self.colors["bg"], pady=30)
        self.actions_bar.pack(fill="x", padx=40)
        
        self.btn_copy = tk.Button(self.actions_bar, text="📋 COPY TRANSLATION", command=self.copy_to_clipboard, 
                                 bg=self.colors["button"], fg=self.colors["text"], border=0, padx=30, pady=12, 
                                 activebackground=self.colors["button_hover"], cursor="hand2", font=("Inter", 10, "bold"))
        self.btn_copy.pack(side="left", padx=(0, 10))
        
        self.btn_clear = tk.Button(self.actions_bar, text="🗑️ CLEAR WORKSPACE", command=self.clear_text, 
                                  bg=self.colors["button"], fg=self.colors["text"], border=0, padx=30, pady=12, 
                                  activebackground=self.colors["button_hover"], cursor="hand2", font=("Inter", 10, "bold"))
        self.btn_clear.pack(side="left", padx=10)

        # Footer
        self.footer = tk.Frame(self.scrollable_frame, bg=self.colors["bg"], pady=10)
        self.footer.pack(fill="x", padx=40, side="bottom")
        
        tk.Label(self.footer, text="Powered by Modern AI Engines", fg=self.colors["sub_text"], 
                 bg=self.colors["bg"], font=("Inter", 9)).pack(side="left")
        
        tk.Button(self.footer, text="v3.0 Info", command=self.open_about_page, 
                  bg=self.colors["bg"], fg=self.colors["sub_text"], font=("Inter", 9, "underline"), 
                  border=0, cursor="hand2", activebackground=self.colors["bg"]).pack(side="right")

    def update_status(self, text, type="normal"):
        color = self.colors["sub_text"]
        if type == "success": color = self.colors["accent"]
        elif type == "error": color = self.colors["stop"]
        elif type == "accent": color = self.colors["accent_blue"]
        self.status_label.config(text=f"● {text.upper()}", fg=color)

    def clear_text(self):
        self.input_text.delete("1.0", tk.END)
        self.output_text.delete("1.0", tk.END)
        self.update_status("CLEARED", "success")
        time.sleep(0.5)
        self.update_status("READY", "normal")

    def copy_to_clipboard(self):
        text = self.output_text.get("1.0", tk.END).strip()
        if text:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.update_status("COPIED TO CLIPBOARD!", "success")
            time.sleep(0.5)
            self.update_status("READY", "normal")
        else:
            self.update_status("NOTHING TO COPY", "error")

    def play_audio(self, text, lang):
        """Threaded audio generation and playback"""
        try:
            filename = f"voice_{int(time.time())}.mp3"
            voice = gTTS(text, lang=lang)
            voice.save(filename)
            
            try:
                playsound(filename)
            except:
                if os.name == 'nt': os.system(f'start /min "" "{filename}"')
                time.sleep(2)
            
            try: os.remove(filename)
            except: pass
        except Exception:
            pass

    def translation_loop(self):
        r = sr.Recognizer()
        r.pause_threshold = 0.8  # Faster detection of silence
        
        with sr.Microphone() as source:
            # Adjust for ambient noise once at the start for speed
            self.root.after(0, lambda: self.update_status("CALIBRATING...", "accent"))
            r.adjust_for_ambient_noise(source, duration=1)
            
            while self.keep_running:
                in_lang_name = self.input_lang_combo.get()
                out_lang_name = self.output_lang_combo.get()
                
                in_lang = self.language_codes.get(in_lang_name, "hi")
                out_lang = self.language_codes.get(out_lang_name, "en")

                self.root.after(0, lambda: self.update_status("LISTENING...", "accent"))
                try:
                    audio = r.listen(source, timeout=3, phrase_time_limit=10)
                    self.root.after(0, lambda: self.update_status("PROCESSING...", "accent"))
                    
                    speech_text = r.recognize_google(audio, language=in_lang)
                    if not self.keep_running: break
                    
                    self.root.after(0, lambda t=speech_text: (self.input_text.insert(tk.END, f"{t}\n"), self.input_text.see(tk.END)))
                    
                    # Parallel translation and immediate UI update
                    translated_text = GoogleTranslator(source=in_lang, target=out_lang).translate(text=speech_text)
                    self.root.after(0, lambda t=translated_text: (self.output_text.insert(tk.END, f"{t}\n"), self.output_text.see(tk.END)))

                    # Non-blocking audio playback
                    threading.Thread(target=self.play_audio, args=(translated_text, out_lang), daemon=True).start()
                    
                    self.root.after(0, lambda: self.update_status("READY", "success"))

                except (sr.WaitTimeoutError, sr.UnknownValueError):
                    self.root.after(0, lambda: self.update_status("READY", "success"))
                except Exception as e:
                    self.root.after(0, lambda err=str(e): self.update_status(f"ERROR: {err[:20]}", "error"))

                time.sleep(0.05)

    def run_translator(self):
        if not self.keep_running:
            self.keep_running = True
            self.btn_run.config(text="● SESSION ACTIVE", bg=self.colors["button"], fg=self.colors["sub_text"], state="disabled")
            self.update_status("SESSION STARTED", "success")
            thread = threading.Thread(target=self.translation_loop, daemon=True)
            thread.start()

    def kill_execution(self):
        self.keep_running = False
        self.btn_run.config(text="▶ START LISTENING", bg=self.colors["accent"], fg="#FFFFFF", state="normal")
        self.update_status("SESSION STOPPED", "error")

    def open_about_page(self):
        about = tk.Toplevel(self.root)
        about.title("Information")
        about.geometry("500x400")
        about.configure(bg=self.colors["card_bg"])
        
        tk.Label(about, text="Voice Translator Pro 3.0", fg=self.colors["accent_blue"], 
                 bg=self.colors["card_bg"], font=("Inter", 18, "bold"), pady=30).pack()
        
        info_text = tk.Text(about, bg=self.colors["card_bg"], fg=self.colors["text"], font=("Inter", 11), 
                             borderwidth=0, wrap="word", height=8, padx=40)
        info_text.insert("1.0", "Precision Real-Time Voice Translation.\n\n"
                                 "Upgraded for Version 3.0:\n"
                                 "• Clean Workspace Design\n"
                                 "• Enhanced Language Detection\n"
                                 "• Premium UI Theme\n"
                                 "• High-Performance Async Architecture\n\n"
                                 "Ensure microphone access and internet availability.")
        info_text.config(state="disabled")
        info_text.pack(fill="x")

        tk.Button(about, text="DISMISS", command=about.destroy, bg=self.colors["button"], fg=self.colors["text"], 
                  border=0, padx=30, pady=12, activebackground=self.colors["button_hover"], cursor="hand2", font=("Inter", 10, "bold")).pack(pady=30)

if __name__ == "__main__":
    root = tk.Tk()
    app = VoiceTranslatorApp(root)
    root.mainloop()
