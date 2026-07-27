class QuizTimeGame:
    """五题选择题小游戏，答对至少三题即可通关。"""

    PASS_SCORE = 3
    QUESTIONS = (
        (("2 + 3 = ?", "Choose the answer."), ("4", "5", "6"), 1),
        (("5 x 2 = ?", "Choose the answer."), ("7", "10", "12"), 1),
        (("Sky is usually...", "Choose the answer."), ("BLUE", "RED", "GREEN"), 0),
        (("Which is biggest?", "Choose the answer."), ("SUN", "MOON", "STAR"), 0),
        (("9 - 4 = ?", "Choose the answer."), ("3", "4", "5"), 2),
    )

    def __init__(self):
        self.reset()

    @property
    def question_number(self):
        return self.question + 1

    @property
    def question_data(self):
        return self.QUESTIONS[self.question]

    @property
    def lines(self):
        return self.question_data[0]

    @property
    def choices(self):
        return self.question_data[1]

    def reset(self):
        self.question = 0
        self.selection = 0
        self.score = 0
        self.answered = False
        self.last_correct = False
        self.cleared = False
        self.over = False

    def move_selection(self, delta):
        if not self.answered:
            self.selection = (self.selection + delta) % len(self.choices)

    def submit(self):
        if self.answered or self.cleared or self.over:
            return None
        self.answered = True
        self.last_correct = self.selection == self.question_data[2]
        if self.last_correct:
            self.score += 1
            return "correct"
        return "wrong"

    def next_question(self):
        if not self.answered or self.cleared or self.over:
            return None
        if self.question == len(self.QUESTIONS) - 1:
            if self.score >= self.PASS_SCORE:
                self.cleared = True
                return "clear"
            self.over = True
            return "over"
        self.question += 1
        self.selection = 0
        self.answered = False
        return "next"
