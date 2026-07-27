class QuizTimeGame:
    """五题随机选择题小游戏，答对至少三题即可通关。"""

    PASS_SCORE = 3
    QUESTION_COUNT = 5
    _last_signature = None

    def __init__(self, seed=1):
        self.seed = seed & 0x7FFFFFFF
        self.questions = self._new_questions()
        self.reset()

    def _next_random(self):
        self.seed = (1103515245 * self.seed + 12345) & 0x7FFFFFFF
        return self.seed

    def _make_choices(self, answer):
        choices = [answer]
        while len(choices) < 3:
            offset = 1 + self._next_random() % 5
            candidate = answer - offset if self._next_random() % 2 else answer + offset
            if candidate >= 0 and candidate not in choices:
                choices.append(candidate)
        for index in range(len(choices) - 1, 0, -1):
            swap = self._next_random() % (index + 1)
            choices[index], choices[swap] = choices[swap], choices[index]
        return tuple(str(value) for value in choices), choices.index(answer)

    def _make_question(self, kind):
        if kind == 0:
            left = 3 + self._next_random() % 7
            right = 3 + self._next_random() % 7
            answer = left + right
            prompt = "%d + %d = ?" % (left, right)
        elif kind == 1:
            left = 11 + self._next_random() % 10
            right = 3 + self._next_random() % 6
            answer = left - right
            prompt = "%d - %d = ?" % (left, right)
        else:
            left = 2 + self._next_random() % 5
            right = 3 + self._next_random() % 6
            answer = left * right
            prompt = "%d x %d = ?" % (left, right)
        choices, correct = self._make_choices(answer)
        return ((prompt, "Choose the answer."), choices, correct)

    def _new_questions(self):
        while True:
            questions = tuple(
                self._make_question((index + self._next_random()) % 3)
                for index in range(self.QUESTION_COUNT)
            )
            signature = tuple(question[0][0] for question in questions)
            if signature != self.__class__._last_signature:
                self.__class__._last_signature = signature
                return questions

    @property
    def question_number(self):
        return self.question + 1

    @property
    def question_data(self):
        return self.questions[self.question]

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
        if self.question == len(self.questions) - 1:
            if self.score >= self.PASS_SCORE:
                self.cleared = True
                return "clear"
            self.over = True
            return "over"
        self.question += 1
        self.selection = 0
        self.answered = False
        return "next"
