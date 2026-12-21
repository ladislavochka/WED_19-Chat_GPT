from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
import json, os, re

class AI:
    def __init__(self):
        self.file = 'brain.json'
        if os.path.exists(self.file):
            self.load_brain()
        else:
            self.brain = {
                'Привіт': 'Привіт! Як я можу допомогти вам сьогодні?',
                'Як справи?': 'У мене все добре, дякую! А у вас?',
                'Що ти можеш робити?': 'Я можу відповідати на ваші запитання та навчатися новим речам.',
                'Хто ти?': 'Я ChatGPT, штучний інтелект, який може відповідати на ваші запитання та навчатися новим речам.',
            }
            self.save_brain()
    def load_brain(self):
        try: 
            with open(self.file, 'r', encoding='utf-8') as file:
                self.brain = json.load(file)
        except:
            self.brain = {}
    def save_brain(self):
        with open(self.file, 'w', encoding='utf-8') as file:
            json.dump(self.brain, file, ensure_ascii=False, indent=4)
    def words (self, text):
        text = text.lower()
        words = re.findall(r"[а-яіїєґa-z0-9]", text)
        stop_words = {'і', 'в', 'на', 'з', 'що', 'як', 'у', 'до', 'та', 'не', 'це', 'для', 'я', 'ти', 'ви', 'ми'}
        return set(word for word in words if word not in stop_words)
    def similarity(self, text1, text2):
        words1 = self.words(text1)
        words2 = self.words(text2)
        if not words1 or not words2:
            return 0.0
        common_words = words1.intersection(words2)
        return len(common_words) / max(len(words1), len(words2))
    def get_answer(self, question):
        best_answer = None
        best_score = 0
        for save_question, answer in self.brain.items():
            score = self.similarity(question, save_question)
            if score > best_score:
                best_score = score
                best_answer = answer
        return (best_answer, best_score) if best_answer >= 0.35 else (None, best_score)
    def teach(self, question, answer):
        self.brain[question.lower()] = answer
        self.save_brain()
class ChatGPTApp(App):
    def build(self):
        self.ai = AI()
        self.learning_mode = None
        self.learning_questions = None
        main = BoxLayout(orientation='horizontal')
        sidebar = BoxLayout(orientation='vertical', size_hint_x=0.25, padding=10, spacing=10)
        logo = Label(text='ChatGPT', font_size=22, size_hint_y=None, height=50)
        sidebar.add_widget(logo)
        new_chat = Button(text='+ New Chat', size_hint_y=None, height=45)
        new_chat.bind(on_release=self.new_chat)
        sidebar.add_widget(new_chat)
        teacher_button = Button(text='Teach Me', size_hint_y=None, height=40)
        teacher_button.bind(on_release=self.teach_me)
        sidebar.add_widget(teacher_button)
        sidebar.add_widget(Label(size_hint_y=None, height=20))
        content = BoxLayout(orientation='vertical', padding=20)
        header = Label(text='ChatGPT', font_size=26, size_hint_y=None, height=60)
        content.add_widget(header)
        self.messages = BoxLayout(orientation='vertical', size_hint_y=None, spacing=10)
        self.messages.bind(minimum_height=self.messages.setter('height'))
        self.scroll = ScrollView()
        self.scroll.add_widget(self.messages)
        content.add_widget(self.scroll)
        botton = BoxLayout(size_hint_y=None, height=55, spacing=10)
        self.input = TextInput(hint_text = "Enter your question...", multiline=False)
        self.input.bind(on_text_validate=self.send_message)
        send = Button(text='▶️', size_hint_x=None, width=55)
        send.bind(on_press=self.send_message)
        botton.add_widget(self.input)
        botton.add_widget(send)
        content.add_widget(botton)
        main.add_widget(sidebar)
        main.add_widget(content)
        self.add_message("Hello! I'm ChatGPT. How can I assist you today?")
        return main
    def add_message(self, message):
        label = Label(text=message, size_hint_y=None, halign='left', valign='top')
        label.bind(texture_size=lambda obj, size: setattr(obj, 'height', size[1] + 20))
        self.messages.add_widget(label)
        self.scroll.scroll_y = 0
    def send_message(self, instance):
        text = self.input.text.strip()
        if not text:
            return
        self.add_message(f"You\n:"+ text)
        self.input.text = ''
        if self.learning_mode == "question":
            self.learning_questions = text
            self. learning_mode = "answer"
            self.add_message("Please provide the answer for this question.")
            return 
        if self.learning_mode == "answer":
            self.ai.teach(self.learning_questions, text)
            self.add_message("Thank you! I've learned something new.")
            self.learning_mode = None
            self.learning_questions = None
            return
        answer, score = self.ai.get_answer(text)
        if answer:
            self.add_message(f"ChatGPT\n: {answer} (Confidence: {score:.2f})")
        else:
            self.learning_questions = text
            self.learning_mode = "answer"
            self.add_message("Please provide the answer for this question.")

    def new_chat(self, instance):
        self.messages.clear_widgets()
        self.learning_questions = None
        self.learning_mode = None
        self.add_message("Hello! I'm ChatGPT. How can I assist you today?")
    def teach_me(self, instance):
        self.learning_mode = "question"
        self.learning_questions = None
        self.add_message("Please provide the question you want to teach me.")

ChatGPTApp().run()