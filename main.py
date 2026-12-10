import os
from kivy.app import App
from kivy.graphics import Color, Rectangle
from kivy.storage.jsonstore import JsonStore
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window

Window.clearcolor = (0.06, 0.09, 0.16, 1)
BG_CARD = (0.12, 0.16, 0.24, 1)
ACCENT = (0.3, 0.6, 1, 1)
GREEN = (0.4, 1, 0.5, 1)
RED = (1, 0.45, 0.45, 1)

LESSONS = [
    {
        "title": "Hello, World",
        "text": "print() shows text on the screen. Text inside quotes is called a string.",
        "code": 'print("Hello, World!")',
        "quiz": {
            "question": "What does print('Hi') show?",
            "options": ["Hi", "'Hi'", "print Hi", "An error"],
            "answer": 0,
        },
    },
    {
        "title": "Variables",
        "text": "A variable stores a value under a name. Use = to assign a value.",
        "code": 'name = "Sara"\nage = 25\nprint(name, age)',
        "quiz": {
            "question": "What is x after x = 5 and then x = x + 2?",
            "options": ["5", "2", "7", "52"],
            "answer": 2,
        },
    },
    {
        "title": "Strings",
        "text": "Strings are text. len() counts characters, and .upper() converts them to capitals.",
        "code": 'word = "python"\nprint(len(word))\nprint(word.upper())',
        "quiz": {
            "question": "What does 'abc'.upper() return?",
            "options": ["abc", "ABC", "Abc", "An error"],
            "answer": 1,
        },
    },
    {
        "title": "Numbers and Math",
        "text": "/ divides, // gives the whole-number result, and % gives the remainder.",
        "code": "print(7 / 2)\nprint(7 // 2)\nprint(7 % 2)",
        "quiz": {
            "question": "What is 7 % 2?",
            "options": ["3", "3.5", "1", "0"],
            "answer": 2,
        },
    },
    {
        "title": "Lists",
        "text": "A list holds several items in order. The first item has index 0.",
        "code": 'fruits = ["apple", "banana"]\nfruits.append("mango")\nprint(fruits[0])\nprint(len(fruits))',
        "quiz": {
            "question": "What is ['x', 'y'][1]?",
            "options": ["x", "y", "1", "An error"],
            "answer": 1,
        },
    },
    {
        "title": "If Statements",
        "text": "if runs a block only when its condition is True. Indentation defines the block.",
        "code": 'score = 80\nif score >= 50:\n    print("Passed")\nelse:\n    print("Failed")',
        "quiz": {
            "question": "What prints when score is 30 in the code above?",
            "options": ["Passed", "Failed", "30", "Nothing"],
            "answer": 1,
        },
    },
    {
        "title": "Loops",
        "text": "for repeats a block for each item. range(3) produces 0, 1, and 2.",
        "code": "for i in range(3):\n    print(i)",
        "quiz": {
            "question": "How many times does 'for i in range(4)' run?",
            "options": ["3", "4", "5", "1"],
            "answer": 1,
        },
    },
    {
        "title": "Functions",
        "text": "def creates a reusable block of code. return sends a value back to the caller.",
        "code": "def add(a, b):\n    return a + b\n\nprint(add(2, 3))",
        "quiz": {
            "question": "What does add(2, 3) return?",
            "options": ["23", "5", "2", "3"],
            "answer": 1,
        },
    },
]


def wrap_label(text, **kwargs):
    lbl = Label(text=text, size_hint_y=None, halign="left", valign="top", **kwargs)
    lbl.bind(width=lambda s, w: setattr(s, "text_size", (w, None)))
    lbl.bind(texture_size=lambda s, t: setattr(s, "height", t[1]))
    return lbl


def code_box(code):
    box = BoxLayout(size_hint_y=None, padding=12)
    with box.canvas.before:
        Color(*BG_CARD)
        rect = Rectangle()

    def sync(*_):
        rect.pos = box.pos
        rect.size = box.size

    box.bind(pos=sync, size=sync)
    lbl = wrap_label(code, font_size="16sp", color=(0.7, 1, 0.8, 1))
    lbl.bind(height=lambda s, h: setattr(box, "height", h + 24))
    box.add_widget(lbl)
    return box


def top_bar(title, on_back):
    top = BoxLayout(size_hint_y=None, height=50, spacing=10)
    top.add_widget(Button(text="Back", size_hint_x=0.3, on_release=on_back))
    top.add_widget(Label(text=title, font_size="22sp", bold=True))
    return top


class AppScreen(Screen):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app


class HomeScreen(AppScreen):
    def __init__(self, app, **kwargs):
        super().__init__(app, **kwargs)
        root = BoxLayout(orientation="vertical", padding=20, spacing=10)
        root.add_widget(Label(text="Learn Python", font_size="30sp", bold=True,
                              size_hint_y=None, height=60))
        self.progress = Label(size_hint_y=None, height=30, color=ACCENT)
        root.add_widget(self.progress)

        scroll = ScrollView()
        self.list = BoxLayout(orientation="vertical", spacing=10,
                              size_hint_y=None, padding=(0, 0, 0, 10))
        self.list.bind(minimum_height=self.list.setter("height"))
        scroll.add_widget(self.list)
        root.add_widget(scroll)
        self.add_widget(root)
        self.refresh()

    def refresh(self):
        self.list.clear_widgets()
        for i, lesson in enumerate(LESSONS):
            done = i in self.app.completed
            text = lesson["title"] + ("\n[DONE]" if done else "")
            btn = Button(text=text, size_hint_y=None, height=90)
            btn.bind(on_release=lambda _b, idx=i: self.app.open_lesson(idx))
            self.list.add_widget(btn)
        self.progress.text = f"Completed {len(self.app.completed)} of {len(LESSONS)}"


class LessonScreen(AppScreen):
    def show(self, idx):
        lesson = LESSONS[idx]
        self.clear_widgets()
        root = BoxLayout(orientation="vertical", padding=20, spacing=12)
        root.add_widget(top_bar(lesson["title"], lambda *_: self.app.go_home()))

        scroll = ScrollView()
        content = BoxLayout(orientation="vertical", spacing=14,
                            size_hint_y=None, padding=(0, 0, 0, 10))
        content.bind(minimum_height=content.setter("height"))
        content.add_widget(wrap_label(lesson["text"], font_size="18sp"))
        content.add_widget(code_box(lesson["code"]))
        content.add_widget(Button(text="Take the quiz", size_hint_y=None, height=56,
                                  on_release=lambda *_: self.app.start_quiz(idx)))
        scroll.add_widget(content)
        root.add_widget(scroll)
        self.add_widget(root)


class QuizScreen(AppScreen):
    def show(self, idx):
        quiz = LESSONS[idx]["quiz"]
        self.clear_widgets()
        root = BoxLayout(orientation="vertical", padding=20, spacing=12)
        root.add_widget(top_bar("Quiz", lambda *_: self.app.go_home()))
        root.add_widget(wrap_label(quiz["question"], font_size="20sp"))

        options_box = BoxLayout(orientation="vertical", spacing=10,
                                size_hint_y=None)
        options_box.bind(minimum_height=options_box.setter("height"))
        feedback = wrap_label("", font_size="18sp")
        actions = BoxLayout(size_hint_y=None, height=56, spacing=10)
        buttons = []

        def answer(choice):
            for b in buttons:
                b.disabled = True
            if choice == quiz["answer"]:
                self.app.mark_done(idx)
                feedback.text = "Correct! Lesson completed."
                feedback.color = GREEN
                actions.add_widget(Button(text="Back to lessons",
                                          on_release=lambda *_: self.app.go_home()))
            else:
                feedback.text = "Not quite. Correct answer: " + quiz["options"][quiz["answer"]]
                feedback.color = RED
                actions.add_widget(Button(text="Try again",
                                          on_release=lambda *_: self.show(idx)))

        for i, opt in enumerate(quiz["options"]):
            b = Button(text=opt, size_hint_y=None, height=56,
                       on_release=lambda _b, c=i: answer(c))
            buttons.append(b)
            options_box.add_widget(b)

        root.add_widget(options_box)
        root.add_widget(feedback)
        root.add_widget(actions)
        self.add_widget(root)


class PythonLearnApp(App):
    def build(self):
        self.store = JsonStore(os.path.join(self.user_data_dir, "progress.json"))
        self.completed = set(self.store["done"]["list"]) if self.store.exists("done") else set()

        self.sm = ScreenManager()
        self.home = HomeScreen(self, name="home")
        self.lesson_screen = LessonScreen(self, name="lesson")
        self.quiz_screen = QuizScreen(self, name="quiz")
        for screen in (self.home, self.lesson_screen, self.quiz_screen):
            self.sm.add_widget(screen)
        return self.sm

    def open_lesson(self, idx):
        self.lesson_screen.show(idx)
        self.sm.current = "lesson"

    def start_quiz(self, idx):
        self.quiz_screen.show(idx)
        self.sm.current = "quiz"

    def go_home(self):
        self.home.refresh()
        self.sm.current = "home"

    def mark_done(self, idx):
        self.completed.add(idx)
        self.store.put("done", list=sorted(self.completed))


PythonLearnApp().run()