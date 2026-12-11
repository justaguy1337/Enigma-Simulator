import pygame


class Plugboard:
    ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    MAX_PAIRS = 10
    PAIR_COLORS = [
        "#4cc9f0", "#f77f00", "#80ed99", "#ff6b6b", "#c77dff",
        "#ffd166", "#06d6a0", "#ff99c8", "#a8dadc", "#e9c46a",
    ]

    def __init__(self, pairs=None):
        self.left = self.ALPHABET
        self.right = self.ALPHABET
        self.pairs = []
        self.selected_letter = None
        if pairs:
            self.set_pairs(pairs)

    def set_pairs(self, pairs):
        self.left = self.ALPHABET
        self.right = self.ALPHABET
        self.pairs = []
        used = set()

        for pair in pairs:
            if len(pair) != 2:
                continue
            a, b = pair[0].upper(), pair[1].upper()
            if a not in self.ALPHABET or b not in self.ALPHABET or a == b:
                continue
            if a in used or b in used:
                continue
            if len(self.pairs) >= self.MAX_PAIRS:
                break

            used.add(a)
            used.add(b)
            self.pairs.append(a + b)

            pos_a = self.right.find(a)
            pos_b = self.right.find(b)
            self.left = self.left[:pos_a] + b + self.left[pos_a+1:]
            self.left = self.left[:pos_b] + a + self.left[pos_b+1:]

    def find_pair(self, letter):
        letter = letter.upper()
        for pair in self.pairs:
            if letter in pair:
                return pair
        return None

    def add_pair(self, a, b):
        a, b = a.upper(), b.upper()
        if (
            a not in self.ALPHABET
            or b not in self.ALPHABET
            or a == b
            or self.find_pair(a)
            or self.find_pair(b)
            or len(self.pairs) >= self.MAX_PAIRS
        ):
            return False
        self.set_pairs(self.pairs + [a + b])
        return True

    def remove_pair(self, letter):
        letter = letter.upper()
        updated = [pair for pair in self.pairs if letter not in pair]
        if len(updated) == len(self.pairs):
            return False
        self.set_pairs(updated)
        return True

    def clear_pairs(self):
        self.selected_letter = None
        self.set_pairs([])

    def handle_letter_click(self, letter):
        letter = letter.upper()
        if letter not in self.ALPHABET:
            return None

        if self.find_pair(letter):
            self.selected_letter = None
            self.remove_pair(letter)
            return "removed"

        if self.selected_letter is None:
            if len(self.pairs) >= self.MAX_PAIRS:
                return "limit_reached"
            self.selected_letter = letter
            return "selected"

        if self.selected_letter == letter:
            self.selected_letter = None
            return "cancelled"

        first = self.selected_letter
        self.selected_letter = None
        if self.add_pair(first, letter):
            return "paired"
        return "limit_reached"

    def forward(self, signal):
        letter = self.right[signal]
        signal = self.left.find(letter)
        return signal

    def backward(self, signal):
        letter = self.left[signal]
        signal = self.right.find(letter)
        return signal

    def draw(self, screen, x, y, w, h, font):

        # rectangle
        r = pygame.Rect(x, y, w, h)
        pygame.draw.rect(screen, "white", r, width=2, border_radius=15)

        letter_colors = {}
        for idx, pair in enumerate(self.pairs):
            color = self.PAIR_COLORS[idx % len(self.PAIR_COLORS)]
            letter_colors[pair[0]] = color
            letter_colors[pair[1]] = color

        # letters
        for i in range(26):
            row_y = y + (i + 1) * h / 27
            for side_letter, center_x in (
                (self.left[i], x + w / 4),
                (self.right[i], x + w * 3 / 4),
            ):
                is_selected = side_letter == self.selected_letter
                color = "white" if is_selected else letter_colors.get(side_letter, "grey")
                rendered = font.render(side_letter, True, color)
                text_box = rendered.get_rect(center=(center_x, row_y))
                if is_selected:
                    pygame.draw.rect(screen, "teal", text_box.inflate(6, 2), border_radius=8)
                screen.blit(rendered, text_box)
