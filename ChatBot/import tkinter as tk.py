import tkinter as tk
from tkinter import scrolledtext
import time 
import threading

last_topic=""
Conversation_history = []
MAX_HISTORY = 5


PRIMARY_COLOR = "#1D6B7882"
HOVER_COLOR ="#04182e" 
BOT_COLOR ="#184723"
BG_LIGHT ="#F8F9FA"   
INPUT_FOCUS_COLOR ="#007BFF"


bot_y_pos =10
bot_y_velocity = 0.5

#---- Data Structures----

PYTHON_KEYWORDS =["def","for","in","range","if","else","return","print"]
KEYWORD_COLOR = "#320E32"



PRIMARY_RESPONSES = {
     "hi": "Hello! 👋 I'm your Programming Helper Chatbot.",
    "how are you": "I'm a program 🤖, so I don't have feelings, but I'm ready to compute! How can I assist you?",
    "what is your name": "I am the Programming Chatbot Assistant ⚙️, built to help you learn Python and data structures.",
    "bye": "Goodbye! 👋 Keep learning and coding!",

    # Programming Concepts (Includes formatted code snippets)
    "variable": "A variable is used to store a value. It's the most basic building block.\n\n```python\n# Syntax: name = value\nx = 10\nname = 'Alice'\n```",
    "list": "A list stores multiple values in an ordered, changeable collection.\n\n```python\n# Lists use square brackets\nfruits = ['apple', 'banana', 'mango']\nprint(fruits[1]) # Output: banana\n```",
    "loop": "A loop repeats a block of code until a condition is met, saving you effort.\n\n```python\n# This loop runs 3 times\nfor i in range(3):\n    print(i)\n```",
    "function": "A function is a reusable block of code that performs a specific task.\n\n```python\ndef greet(name):\n    return f'Hello, {name}!'\n\nmessage = greet('Coder')\nprint(message)\n```",
    "oop": "OOP (Object-Oriented Programming) organizes code using classes and objects to model real-world concepts.",
    
    # Contextual Responses
    "context_variable_after_list": "Since we just talked about lists, remember that a variable is simply a single container, while a list is a container for *many* variables.",
    "context_function_after_loop": "Functions are perfect for wrapping up the code that your loops execute, making it reusable!",
    
    # Sentiment/Help Responses
    "sentiment_help": "I hear you need help. Don't worry, coding can be tricky! Which specific error are you facing, or what are you stuck on? 🤔",

    "__default__": "Sorry, I don’t understand that yet. I can help with **variables**, **lists**, **loops**, **functions**, or **OOP**."
}

#2.Keyword Map (Maps multiple synonyms/phrases to a single primary key)
KEYWORD_MAP ={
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

#3. Sentiment Triggers
SENTIMENT_TRIGGERS = ["help","error","stuck","bug","frustratetd","can't figure out"]

#LOGIC FUNCTIONS


def get_response(user_input):
    global last_topic,Conversation_history
    text = user_input.lower().strip()

    #1. sentiment check (Highest priority)
    if any (trigger in text for trigger in SENTIMENT_TRIGGERS):
        last_topic= "sentment"
        return PRIMARY_RESPONSES["sentiment_help"]
    
    #2. priority checks for direct matches/questions
    if "how are you"in text:
        last_topic="greeting"
        return PRIMARY_RESPONSES["how are you"]
    if "what is your name"in text or "your name"in text:
        last_topic= "greeting"
        return PRIMARY_RESPONSES["what is your name "]
    
    #3. main keyword and contextual matching

    for primary_key, synonyms in KEYWORD_MAP.items():
        if primary_key in ["how are you","what is your name"]:continue
        

        for synonym in synonyms:
            if synonym in text:
                #handle context
                if primary_key == "variable"and last_topic== "list":
                 last_topic = primary_key
                 return PRIMARY_RESPONSES["context_variable_after_list"]
                
                if primary_key=="function"and last_topic=="loop":
                    last_topic=primary_key
                    return PRIMARY_RESPONSES["context_variable_after_list"]
                

                #handle normal response
                last_topic = primary_key
                return PRIMARY_RESPONSES.get(primary_key,PRIMARY_RESPONSES["__default__"])
            
            #4.default fallback
            last_topic=""
            return PRIMARY_RESPONSES["__default__"]
        
        def apply_syntax_highlighting(text_widget,text_to_type, start_index):
            """ Applies coloring to code keywords found in the text being typed."""
            for keyword in PYTHON_KEYWORDS:

                #check if the keyword exists in the string being typed
                start =0
                while True:
                    start=text_to_type.find(keyword,start)
                    if start==-1:
                        break
                    #ensure the found string is a full word (basic check)
                    if(start==0 or not text_to_type[start-1].isalnum())and \
                    (start+ len(keyword)==len(text_to_type)or not text_to_type[start+len(keyword)].isalnum):
                        
                        #apply tag to the current keyword instance
                        tag_name = f"kw_{keyword}"
                        tag_start =f"{start_index}+{start}c"
                        tag_end =f"{start_index}+{start+ len(keyword)}c"
                        text_widget.tag_add(tag_name,tag_start, tag_end)

                        start += len(keyword)
                        
                        def type_text(text_widget,message,tag):
                            global Conversation_history

                            text_widget.config(state=tk.NORMAL)
                            #check for code blocks
                            if '```python'in message:
                                parts =message.split('```python')

                                #part 1: text before code
                                for char in parsts[0]:
                                    text_widget.insert(tk.END,char,tag)
                                    text_widget.update()
                                    time.sleep(0.01)

                                    #part 2: the code block(identified by the code tag 'code')
                                    code_block_end =parts[1].find('```')
                                    code_text = parts[1][:code_block_end]

                                    #Insert code with special tag for background/font
                                    text_widget.insert(tk.END, '```python\n','code_delimiter')
                                    text_widget.update()
                                    time.sleep(0.05)

                                    current_index =text_widget.index(tk.END)
                                    
                                    
                                    #type and hihhlight code line by line
                                    for line in code_text.split('\n'):
                                        line_to_type = line + '\n'
                                        for char in line_to_type:
                                            text_widget.insert(tk.END, char,'code')
                                            text_widget.update()
                                            time.sleep(0.005) #for faster typing code
                                            
                                            #apply syntax highlighting after line is typed