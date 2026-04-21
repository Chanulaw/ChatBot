import tkinter as tk
from tkinter import scrolledtext
import time
import threading


last_topic = "" 
conversation_history = [] 
MAX_HISTORY = 5


PRIMARY_COLOR = "#007BFF"  
HOVER_COLOR = "#0056b3"   
BOT_COLOR = "#28A745"      
BG_LIGHT = "#F8F9FA"       
INPUT_FOCUS_COLOR = "#007BFF"

bot_y_pos = 10
bot_y_velocity =0.5




PYTHON_KEYWORDS = ["def", "for", "in", "range", "if", "else", "return", "print"]
KEYWORD_COLOR = "#800080" 


PRIMARY_RESPONSES = {
    "hi": "Hello! 👋 I'm your Programming Helper Chatbot.",
    "how are you": "I'm a program 🤖, so I don't have feelings, but I'm ready to compute! How can I assist you?",
    "what is your name": "I am the Programming Chatbot Assistant ⚙️, built to help you learn Python and data structures.",
    "bye": "Goodbye! 👋 Keep learning and coding!",

   
    "variable": "A variable is used to store a value. It's the most basic building block.\n\n```python\n# Syntax: name = value\nx = 10\nname = 'Alice'\n```",
    "list": "A list stores multiple values in an ordered, changeable collection.\n\n```python\n# Lists use square brackets\nfruits = ['apple', 'banana', 'mango']\nprint(fruits[1]) # Output: banana\n```",
    "loop": "A loop repeats a block of code until a condition is met, saving you effort.\n\n```python\n# This loop runs 3 times\nfor i in range(3):\n    print(i)\n```",
    "function": "A function is a reusable block of code that performs a specific task.\n\n```python\ndef greet(name):\n    return f'Hello, {name}!'\n\nmessage = greet('Coder')\nprint(message)\n```",
    "oop": "OOP (Object-Oriented Programming) organizes code using classes and objects to model real-world concepts.",
    
  
    "context_variable_after_list": "Since we just talked about lists, remember that a variable is simply a single container, while a list is a container for *many* variables.",
    "context_function_after_loop": "Functions are perfect for wrapping up the code that your loops execute, making it reusable!",
    

    "sentiment_help": "I hear you need help. Don't worry, coding can be tricky! Which specific error are you facing, or what are you stuck on? 🤔",

    "__default__": "Sorry, I don’t understand that yet. I can help with **variables**, **lists**, **loops**, **functions**, or **OOP**."
}


KEYWORD_MAP = {
    "list": ["list", "array", "collection of items", "set of data"],
    "variable": ["variable", "what is x", "store value", "data container"],
    "loop": ["loop", "repeat code", "iterate", "for loop", "while loop"],
    "function": ["function", "method", "def", "reusable code"],
    "oop": ["oop", "object oriented", "class", "object"],
    "hi": ["hi", "hello", "hey", "hii"],
    "what is your name": ["your name", "what is your name", "who are you"],
    "how are you": ["how are you", "you ok", "doing"],
    "bye": ["bye", "goodbye", "see ya", "cya"],
}


SENTIMENT_TRIGGERS = ["help", "error", "stuck", "bug", "frustrated", "can't figure out"]




def get_response(user_input):
    global last_topic, conversation_history
    text = user_input.lower().strip()
    
    
    if any(trigger in text for trigger in SENTIMENT_TRIGGERS):
        last_topic = "sentiment"
        return PRIMARY_RESPONSES["sentiment_help"]

    
    if "how are you" in text:
        last_topic = "greeting"
        return PRIMARY_RESPONSES["how are you"]
    if "what is your name" in text or "your name" in text:
        last_topic = "greeting"
        return PRIMARY_RESPONSES["what is your name"]

    
    
    
    for primary_key, synonyms in KEYWORD_MAP.items():
        if primary_key in ["how are you", "what is your name"]: continue
        
        for synonym in synonyms:
            if synonym in text:
                
                if primary_key == "variable" and last_topic == "list":
                    last_topic = primary_key
                    return PRIMARY_RESPONSES["context_variable_after_list"]
                
                if primary_key == "function" and last_topic == "loop":
                    last_topic = primary_key
                    return PRIMARY_RESPONSES["context_function_after_loop"]

                
                last_topic = primary_key
                return PRIMARY_RESPONSES.get(primary_key, PRIMARY_RESPONSES["__default__"])


    
    last_topic = ""
    return PRIMARY_RESPONSES["__default__"]


def apply_syntax_highlighting(text_widget, text_to_type, start_index):
    """Applies coloring to code keywords found in the text being typed."""
    for keyword in PYTHON_KEYWORDS:
        
        start = 0
        while True:
            start = text_to_type.find(keyword, start)
            if start == -1:
                break
            
            
            if (start == 0 or not text_to_type[start-1].isalnum()) and \
               (start + len(keyword) == len(text_to_type) or not text_to_type[start + len(keyword)].isalnum()):
                
                
                tag_name = f"kw_{keyword}"
                tag_start = f"{start_index}+{start}c"
                tag_end = f"{start_index}+{start + len(keyword)}c"
                text_widget.tag_add(tag_name, tag_start, tag_end)

            start += len(keyword)

def type_text(text_widget, message, tag):
    global conversation_history
    
    text_widget.config(state=tk.NORMAL)
    
  
    if '```python' in message:
        parts = message.split('```python')
        
        
        for char in parts[0]:
            text_widget.insert(tk.END, char, tag)
            text_widget.update()
            time.sleep(0.01)

        
        code_block_end = parts[1].find('```')
        code_text = parts[1][:code_block_end]
        
       
        text_widget.insert(tk.END, '```python\n', 'code_delimiter')
        text_widget.update()
        time.sleep(0.05)
        
        current_index = text_widget.index(tk.END)
        
       
        for line in code_text.split('\n'):
            line_to_type = line + '\n'
            for char in line_to_type:
                text_widget.insert(tk.END, char, 'code')
                text_widget.update()
                time.sleep(0.005) 

            
            current_line_start = text_widget.index(f"{current_index} - 1 lines")
            apply_syntax_highlighting(text_widget, line, current_line_start)


        
        text_widget.insert(tk.END, '```', 'code_delimiter')
        text_widget.insert(tk.END, '\n\n')
        
    else:
       
        for char in message:
            text_widget.insert(tk.END, char, tag)
            text_widget.update()
            time.sleep(0.01)
        text_widget.insert(tk.END, "\n\n")

    
    text_widget.config(state=tk.DISABLED)
    text_widget.see(tk.END)

    
    if conversation_history and conversation_history[-1][1] is None:
        conversation_history[-1] = (conversation_history[-1][0], message)




def send_message(event=None):
    global conversation_history
    user_input = entry_box.get().strip()
    if not user_input:
        return

   
    conversation_history.append((user_input, None))
    if len(conversation_history) > MAX_HISTORY:
        conversation_history.pop(0)

    
    chat_area.config(state=tk.NORMAL)
    chat_area.insert(tk.END, f"You: {user_input}\n", "user")
    chat_area.config(state=tk.DISABLED)
    chat_area.see(tk.END)
    entry_box.delete(0, tk.END)
    
    entry_box.config(highlightcolor=PRIMARY_COLOR, highlightbackground="#DEE2E6") 
    
    
    response = get_response(user_input)
    
    threading.Thread(target=type_text, args=(chat_area, f"Bot: {response}", "bot")).start()

def on_enter(event):
    send_button.config(bg=HOVER_COLOR)

def on_leave(event):
    send_button.config(bg=PRIMARY_COLOR)

def on_focus_in(event):
    entry_box.config(highlightbackground=INPUT_FOCUS_COLOR, highlightcolor=INPUT_FOCUS_COLOR, highlightthickness=2)

def on_focus_out(event):
    entry_box.config(highlightbackground="#DEE2E6", highlightcolor="#DEE2E6", highlightthickness=1)

def animate_bot_head():
    global bot_y_pos, bot_y_velocity
    
    bot_y_pos += bot_y_velocity
    if bot_y_pos > 15 or bot_y_pos < 5: 
        bot_y_velocity *= -1
    
    canvas_title.delete("all")
    canvas_title.create_text(280, 20, text="Programming Chatbot Assistant", font=("Helvetica", 16, "bold"), fill="white")
    canvas_title.create_oval(10, bot_y_pos, 30, bot_y_pos + 20, fill=BOT_COLOR, outline="white", width=1)
    canvas_title.create_oval(17, bot_y_pos + 5, 23, bot_y_pos + 11, fill="white", outline="")
    
    window.after(60, animate_bot_head)


window = tk.Tk()
window.title("Programming Chatbot 💬")
window.geometry("560x650")
window.config(bg=BG_LIGHT)


def configure_tags():
    chat_area.tag_config("user", foreground=PRIMARY_COLOR, font=("Arial", 11, "bold")) 
    chat_area.tag_config("bot", foreground=BOT_COLOR, font=("Arial", 11)) 
    
   
    chat_area.tag_config("code", background="#F0F0F0", font=("Courier New", 10), foreground="#333333", lmargin1=10, lmargin2=10)
    chat_area.tag_config("code_delimiter", foreground="#555555", font=("Courier New", 10, "italic")) # For the ```python markers
    
    
    for keyword in PYTHON_KEYWORDS:
        chat_area.tag_config(f"kw_{keyword}", foreground=KEYWORD_COLOR, font=("Courier New", 10, "bold"))
    

canvas_title = tk.Canvas(window, height=40, bg=PRIMARY_COLOR, highlightthickness=0)
canvas_title.pack(fill=tk.X, pady=(0, 10))
animate_bot_head()


chat_area = scrolledtext.ScrolledText(window, wrap=tk.WORD, font=("Arial", 11),
                                     bg="#FFFFFF", fg="#343A40", padx=15, pady=15,
                                     borderwidth=0, relief=tk.FLAT)
chat_area.pack(padx=15, pady=(0, 10), fill=tk.BOTH, expand=True)
configure_tags() 
chat_area.config(state=tk.DISABLED)


entry_frame = tk.Frame(window, bg=BG_LIGHT)
entry_frame.pack(fill=tk.X, padx=15, pady=(0, 15))


entry_box = tk.Entry(entry_frame, font=("Arial", 12), bg="white",
                     highlightthickness=1, highlightbackground="#DEE2E6", highlightcolor="#DEE2E6",
                     relief=tk.FLAT, borderwidth=1)
entry_box.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10), ipady=8)
entry_box.bind("<Return>", send_message)
entry_box.bind("<FocusIn>", on_focus_in)
entry_box.bind("<FocusOut>", on_focus_out)


send_button = tk.Button(entry_frame, text="Send ➔", command=send_message,
                        bg=PRIMARY_COLOR, fg="white", font=("Arial", 12, "bold"),
                        activebackground=HOVER_COLOR, relief=tk.FLAT, 
                        padx=20, pady=8, cursor="hand2")
send_button.pack(side=tk.RIGHT)
send_button.bind("<Enter>", on_enter)
send_button.bind("<Leave>", on_leave)


window.mainloop()