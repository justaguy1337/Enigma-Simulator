import asyncio
import pygame

from keyboard import Keyboard
from plugboard import Plugboard
from rotor import Rotor
from reflector import Reflector
from enigma import Enigma
from draw import draw
from forbiddenKey import all_keys_filtered

# setup pygame
pygame.init()
pygame.font.init()
pygame.display.set_caption("Enigma Simulator")

# create fonts
MONO = pygame.font.SysFont("FreeMono", 25)
BOLD = pygame.font.SysFont("FreeMono", 25, bold=True)

# global variables
WIDTH = 1600
HEIGHT = 900
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
MARGIN = {'top': 200, 'bottom': 100, 'left': 100, 'right': 100}
GAP = 150

INPUT = ""
OUTPUT = ""
PATH = []

# historical enigma rotors and reflectors
ROTOR_SPECS = {
    "I": ("EKMFLGDQVZNTOWYHXUSPAIBRCJ", "Q"),
    "II": ("AJDKSIRUXBLHWTMCQGZNPYFVOE", "E"),
    "III": ("BDFHJLCPRTXVZNYEIWGAKMUSQO", "V"),
    "IV": ("ESOVPZJAYQUIRHXLNFTGKDCMWB", "J"),
    "V": ("VZBRGITYUPSDNHLXAWMJQOFECK", "Z"),
}

A = Reflector("EJMZALYXVBWFCRQUONTSPIKHGD")
B = Reflector("YRUHQSLDPXNGOKMIEBFZCWVJAT")
C = Reflector("FVPJIAOYEDRZXWGCTKUQSBNMHL")

# keyboard and plugboard
KB = Keyboard()
PB = Plugboard(["PB", "JL", "MN", "OU"])

AVAILABLE_REFLECTORS = {"A": A, "B": B, "C": C}

# defaults
selected_reflector = "B"
selected_rotors = ["I", "II", "III"]
ROT1 = None
ROT2 = None
ROT3 = None
REFL = None
ENIGMA = None


def build_enigma():
    global ROT1, ROT2, ROT3, REFL, ENIGMA
    ROT1 = Rotor(*ROTOR_SPECS[selected_rotors[0]])
    ROT2 = Rotor(*ROTOR_SPECS[selected_rotors[1]])
    ROT3 = Rotor(*ROTOR_SPECS[selected_rotors[2]])
    REFL = AVAILABLE_REFLECTORS[selected_reflector]
    ENIGMA = Enigma(REFL, ROT1, ROT2, ROT3, PB, KB)
    ENIGMA.set_rings((0, 0, 0))
    ENIGMA.set_key("AAA")


build_enigma()

# dropdown variables
dropdown_open = [False, False, False, False]
rotor_options = list(ROTOR_SPECS.keys())
reflector_options = list(AVAILABLE_REFLECTORS.keys())
font = pygame.font.SysFont("Arial", 20)
status_font = pygame.font.SysFont("Arial", 17)
rotors_locked = False
plugboard_notice = ""
plugboard_notice_until = 0

# message bar scroll state
msg_box_rect = pygame.Rect(MARGIN['left'], 20, WIDTH - MARGIN['left'] - MARGIN['right'], 100)
msg_view_rect = pygame.Rect(msg_box_rect.x + 20, msg_box_rect.y + 8, msg_box_rect.width - 40, msg_box_rect.height - 28)
msg_track_rect = pygame.Rect(msg_box_rect.x + 20, msg_box_rect.bottom - 16, msg_box_rect.width - 40, 8)
msg_scroll_x = 0
msg_max_scroll = 0
msg_content_w = 0
msg_dragging = False
msg_drag_offset = 0
msg_auto_scroll = False


def get_message_thumb_rect():
    if msg_max_scroll <= 0 or msg_content_w <= 0:
        return None
    thumb_w = max(48, int(msg_track_rect.width * (msg_view_rect.width / msg_content_w)))
    max_travel = max(1, msg_track_rect.width - thumb_w)
    thumb_x = msg_track_rect.x + int((msg_scroll_x / msg_max_scroll) * max_travel)
    return pygame.Rect(thumb_x, msg_track_rect.y, thumb_w, msg_track_rect.height)


def draw_message_bar(screen):
    global msg_scroll_x, msg_max_scroll, msg_content_w, msg_auto_scroll

    pygame.draw.rect(screen, "#1d1f24", msg_box_rect, border_radius=10)
    pygame.draw.rect(screen, "#32353e", msg_box_rect, width=1, border_radius=10)

    input_surf = BOLD.render(INPUT, True, "white")
    output_surf = MONO.render(OUTPUT, True, "#d1d5db")

    msg_content_w = max(input_surf.get_width(), output_surf.get_width())
    msg_max_scroll = max(0, msg_content_w - msg_view_rect.width)

    if msg_auto_scroll:
        msg_scroll_x = msg_max_scroll
        msg_auto_scroll = False
    else:
        msg_scroll_x = max(0, min(msg_scroll_x, msg_max_scroll))

    input_y = msg_box_rect.y + 28 - input_surf.get_height() // 2
    output_y = msg_box_rect.y + 58 - output_surf.get_height() // 2

    if msg_max_scroll == 0:
        input_x = msg_view_rect.centerx - input_surf.get_width() // 2
        output_x = msg_view_rect.centerx - output_surf.get_width() // 2
        screen.blit(input_surf, (input_x, input_y))
        screen.blit(output_surf, (output_x, output_y))
    else:
        for surf, row_y in ((input_surf, input_y), (output_surf, output_y)):
            if surf.get_width() > msg_scroll_x:
                visible_w = min(msg_view_rect.width, surf.get_width() - msg_scroll_x)
                area = pygame.Rect(msg_scroll_x, 0, visible_w, surf.get_height())
                screen.blit(surf, (msg_view_rect.x, row_y), area=area)

        pygame.draw.rect(screen, "#2a2d35", msg_track_rect, border_radius=4)
        thumb_rect = get_message_thumb_rect()
        if thumb_rect:
            hovered = thumb_rect.collidepoint(pygame.mouse.get_pos())
            thumb_color = "#43aa8b" if msg_dragging else ("#cbd5e1" if hovered else "#7d8590")
            pygame.draw.rect(screen, thumb_color, thumb_rect, border_radius=4)


def update_scroll_from_thumb_x(thumb_x, thumb_w):
    global msg_scroll_x
    max_travel = max(1, msg_track_rect.width - thumb_w)
    clamped_x = max(msg_track_rect.x, min(thumb_x, msg_track_rect.x + max_travel))
    msg_scroll_x = int(((clamped_x - msg_track_rect.x) / max_travel) * msg_max_scroll)
    return clamped_x


def handle_message_scroll_down(pos):
    global msg_dragging, msg_drag_offset

    thumb_rect = get_message_thumb_rect()
    if not thumb_rect:
        return False

    if thumb_rect.collidepoint(pos):
        msg_dragging = True
        msg_drag_offset = pos[0] - thumb_rect.x
        return True

    if msg_track_rect.collidepoint(pos):
        clamped_x = update_scroll_from_thumb_x(pos[0] - thumb_rect.width // 2, thumb_rect.width)
        msg_dragging = True
        msg_drag_offset = pos[0] - clamped_x
        return True

    return False


def get_component_bounds(index):
    w = (WIDTH - MARGIN['left'] - MARGIN['right'] - 5 * GAP) / 6
    h = HEIGHT - MARGIN['top'] - MARGIN['bottom']
    x = MARGIN['left'] + index * (w + GAP)
    y = MARGIN['top']
    return x, y, w, h


def get_plugboard_bounds():
    return get_component_bounds(4)


def get_rotor_spin_buttons():
    btn_w, btn_h = 34, 24
    btn_gap = 8
    total_w = btn_w * 2 + btn_gap
    btn_y = MARGIN['top'] - 32
    buttons = []
    for index, rotor in ((1, ROT1), (2, ROT2), (3, ROT3)):
        col_x, _, col_w, _ = get_component_bounds(index)
        start_x = int(col_x + (col_w - total_w) / 2)
        up_rect = pygame.Rect(start_x, btn_y, btn_w, btn_h)
        down_rect = pygame.Rect(start_x + btn_w + btn_gap, btn_y, btn_w, btn_h)
        buttons.append((rotor, up_rect, down_rect))
    return buttons


def draw_rotor_spin_buttons(screen):
    mouse_pos = pygame.mouse.get_pos()
    for _, up_rect, down_rect in get_rotor_spin_buttons():
        for rect, is_up in ((up_rect, True), (down_rect, False)):
            if rotors_locked:
                bg, border, icon_color = "#1c1e22", "#33363f", "#555a66"
            else:
                hovered = rect.collidepoint(mouse_pos)
                bg = "#353840" if hovered else "#26282e"
                border = "#d1d5db" if hovered else "#5a5f6b"
                icon_color = "#ffffff" if hovered else "#d1d5db"

            pygame.draw.rect(screen, bg, rect, border_radius=6)
            pygame.draw.rect(screen, border, rect, width=1, border_radius=6)

            cx, cy = rect.center
            if is_up:
                points = [(cx, cy - 5), (cx - 6, cy + 4), (cx + 6, cy + 4)]
            else:
                points = [(cx, cy + 5), (cx - 6, cy - 4), (cx + 6, cy - 4)]
            pygame.draw.polygon(screen, icon_color, points)


def handle_rotor_spin_click(pos):
    for rotor, up_rect, down_rect in get_rotor_spin_buttons():
        if up_rect.collidepoint(pos):
            rotor.rotate(forward=True)
            return True
        if down_rect.collidepoint(pos):
            rotor.rotate(forward=False)
            return True
    return False


def get_clear_plugboard_rect():
    pb_x, _, pb_w, _ = get_plugboard_bounds()
    return pygame.Rect(int(pb_x + pb_w + 12), HEIGHT - 81, 76, 32)


def draw_plugboard_controls(screen):
    global plugboard_notice

    if plugboard_notice and pygame.time.get_ticks() > plugboard_notice_until:
        plugboard_notice = ""

    pair_count = len(PB.pairs)
    if rotors_locked:
        status = f"Pairs {pair_count}/{Plugboard.MAX_PAIRS}  |  Locked"
        bg_color, border_color, dot_color, text_color = "#1e2024", "#3a3d45", "#6c757d", "#9ca3af"
    elif PB.selected_letter:
        status = f"Pair {PB.selected_letter} -> ?   ({pair_count}/{Plugboard.MAX_PAIRS})"
        bg_color, border_color, dot_color, text_color = "#162e33", "#43aa8b", "#43aa8b", "#e6fffa"
    elif plugboard_notice:
        status = plugboard_notice
        bg_color, border_color, dot_color, text_color = "#332417", "#f4a261", "#f4a261", "#ffd166"
    else:
        status = f"Pairs {pair_count}/{Plugboard.MAX_PAIRS}"
        bg_color, border_color, dot_color, text_color = "#222428", "#4a4e58", "#43aa8b", "#e5e7eb"

    pb_x, _, pb_w, _ = get_plugboard_bounds()
    text_surf = status_font.render(status, True, text_color)

    # Show 10 mini cable slots in normal/locked states so the 10-pair limit is visually clear
    show_slots = not PB.selected_letter and not plugboard_notice
    slots_width = (Plugboard.MAX_PAIRS * 8 + 10) if show_slots else 0
    pill_w = 28 + text_surf.get_width() + slots_width + 12
    pill_h = 32
    pill_rect = pygame.Rect(int(pb_x + pb_w) - pill_w, HEIGHT - 81, pill_w, pill_h)

    pygame.draw.rect(screen, bg_color, pill_rect, border_radius=8)
    pygame.draw.rect(screen, border_color, pill_rect, width=1, border_radius=8)
    pygame.draw.circle(screen, dot_color, (pill_rect.x + 14, pill_rect.centery), 4)
    screen.blit(text_surf, (pill_rect.x + 25, pill_rect.centery - text_surf.get_height() // 2))

    if show_slots:
        slot_x = pill_rect.x + 25 + text_surf.get_width() + 12
        for i in range(Plugboard.MAX_PAIRS):
            if i < pair_count:
                slot_color = Plugboard.PAIR_COLORS[i % len(Plugboard.PAIR_COLORS)]
            else:
                slot_color = "#3a3d45"
            pygame.draw.circle(screen, slot_color, (slot_x + i * 8 + 3, pill_rect.centery), 3)

    if not rotors_locked and PB.pairs:
        clear_rect = get_clear_plugboard_rect()
        hovered = clear_rect.collidepoint(pygame.mouse.get_pos())
        btn_bg = "#353840" if hovered else "#26282e"
        btn_border = "#d1d5db" if hovered else "#5a5f6b"
        pygame.draw.rect(screen, btn_bg, clear_rect, border_radius=8)
        pygame.draw.rect(screen, btn_border, clear_rect, width=1, border_radius=8)
        clear_text = status_font.render("Clear", True, (240, 240, 240))
        screen.blit(clear_text, clear_text.get_rect(center=clear_rect.center))


def handle_plugboard_click(pos):
    global plugboard_notice, plugboard_notice_until

    if PB.pairs and get_clear_plugboard_rect().collidepoint(pos):
        PB.clear_pairs()
        plugboard_notice = ""
        return True

    pb_x, pb_y, pb_w, pb_h = get_plugboard_bounds()
    pb_rect = pygame.Rect(pb_x, pb_y, pb_w, pb_h)
    if not pb_rect.collidepoint(pos):
        return False

    mx, my = pos
    idx = round((my - pb_y) * 27 / pb_h) - 1
    if not (0 <= idx < 26):
        return False

    row_center_y = pb_y + (idx + 1) * pb_h / 27
    if abs(my - row_center_y) > pb_h / 54:
        return False

    clicked_letter = PB.left[idx] if mx < pb_x + pb_w / 2 else PB.right[idx]
    result = PB.handle_letter_click(clicked_letter)
    if result == "limit_reached":
        plugboard_notice = f"Max {Plugboard.MAX_PAIRS}/10 pairs - unplug a pair first"
        plugboard_notice_until = pygame.time.get_ticks() + 3500
    else:
        plugboard_notice = ""
    return True


DROPDOWN_W = 100
DROPDOWN_H = 32
DROPDOWN_Y = HEIGHT - 81
REFLECTOR_DROPDOWN_X = 100
ROTOR_DROPDOWN_START_X = 360
ROTOR_DROPDOWN_SPACING = 120


def get_dropdown_rect(index):
    if index == 0:
        return pygame.Rect(REFLECTOR_DROPDOWN_X, DROPDOWN_Y, DROPDOWN_W, DROPDOWN_H)
    return pygame.Rect(
        ROTOR_DROPDOWN_START_X + (index - 1) * ROTOR_DROPDOWN_SPACING,
        DROPDOWN_Y,
        DROPDOWN_W,
        DROPDOWN_H,
    )


def get_key_badge_rect():
    return pygame.Rect(720, DROPDOWN_Y, 106, DROPDOWN_H)


def get_reset_button_rect():
    return pygame.Rect(WIDTH - MARGIN['right'] - 96, DROPDOWN_Y, 96, DROPDOWN_H)


def reset_machine():
    global INPUT, OUTPUT, PATH, rotors_locked, dropdown_open
    global plugboard_notice, msg_scroll_x, msg_max_scroll, msg_content_w, msg_dragging, msg_auto_scroll

    INPUT = ""
    OUTPUT = ""
    PATH = []
    rotors_locked = False
    dropdown_open = [False, False, False, False]
    PB.selected_letter = None
    plugboard_notice = ""
    msg_scroll_x = 0
    msg_max_scroll = 0
    msg_content_w = 0
    msg_dragging = False
    msg_auto_scroll = False
    build_enigma()


def draw_rotor_key_badge(screen):
    rect = get_key_badge_rect()
    key_str = f"{ROT1.left[0]}{ROT2.left[0]}{ROT3.left[0]}"
    pygame.draw.rect(screen, "#222428", rect, border_radius=8)
    pygame.draw.rect(screen, "#4a4e58", rect, width=1, border_radius=8)
    label = status_font.render(f"Key: {key_str}", True, "#e5e7eb")
    screen.blit(label, label.get_rect(center=rect.center))


def draw_reset_button(screen):
    rect = get_reset_button_rect()
    hovered = rect.collidepoint(pygame.mouse.get_pos())
    bg = "#353840" if hovered else "#26282e"
    border = "#d1d5db" if hovered else "#5a5f6b"
    pygame.draw.rect(screen, bg, rect, border_radius=8)
    pygame.draw.rect(screen, border, rect, width=1, border_radius=8)
    label = status_font.render("Reset", True, (240, 240, 240))
    screen.blit(label, label.get_rect(center=rect.center))


def draw_dropdowns(screen):
    # reflector dropdown
    rect = get_dropdown_rect(0)
    pygame.draw.rect(screen, (50, 50, 50), rect, border_radius=6)
    pygame.draw.rect(screen, (200, 200, 200), rect, 1, border_radius=6)
    text = font.render(selected_reflector, True, (255, 255, 255))
    screen.blit(text, (rect.x + 10, rect.centery - text.get_height() // 2))

    if dropdown_open[0]:
        for j, option in enumerate(reflector_options):
            oy = rect.y - (j + 1) * DROPDOWN_H
            opt_rect = pygame.Rect(rect.x, oy, DROPDOWN_W, DROPDOWN_H)
            pygame.draw.rect(screen, (70, 70, 70), opt_rect)
            pygame.draw.rect(screen, (200, 200, 200), opt_rect, 1)
            opt_text = font.render(option, True, (255, 255, 255))
            screen.blit(opt_text, (opt_rect.x + 10, opt_rect.centery - opt_text.get_height() // 2))

    # rotor dropdowns
    for i in range(3):
        rect = get_dropdown_rect(i + 1)
        pygame.draw.rect(screen, (50, 50, 50), rect, border_radius=6)
        pygame.draw.rect(screen, (200, 200, 200), rect, 1, border_radius=6)

        text = font.render(selected_rotors[i], True, (255, 255, 255))
        screen.blit(text, (rect.x + 10, rect.centery - text.get_height() // 2))

        if dropdown_open[i + 1]:
            filtered_options = [
                o for o in rotor_options if o not in selected_rotors or o == selected_rotors[i]]
            for j, option in enumerate(filtered_options):
                oy = rect.y - (j + 1) * DROPDOWN_H
                opt_rect = pygame.Rect(rect.x, oy, DROPDOWN_W, DROPDOWN_H)
                pygame.draw.rect(screen, (70, 70, 70), opt_rect)
                pygame.draw.rect(screen, (200, 200, 200), opt_rect, 1)
                opt_text = font.render(option, True, (255, 255, 255))
                screen.blit(opt_text, (opt_rect.x + 10, opt_rect.centery - opt_text.get_height() // 2))


def handle_dropdown_click(pos):
    global selected_reflector

    # reflector dropdown
    rect = get_dropdown_rect(0)
    if rect.collidepoint(pos):
        was_open = dropdown_open[0]
        for k in range(4):
            dropdown_open[k] = False
        dropdown_open[0] = not was_open
        return True
    if dropdown_open[0]:
        for j, option in enumerate(reflector_options):
            oy = rect.y - (j + 1) * DROPDOWN_H
            opt_rect = pygame.Rect(rect.x, oy, DROPDOWN_W, DROPDOWN_H)
            if opt_rect.collidepoint(pos):
                selected_reflector = option
                build_enigma()
                dropdown_open[0] = False
                return True
        dropdown_open[0] = False

    # rotor dropdowns
    for i in range(3):
        rect = get_dropdown_rect(i + 1)
        if rect.collidepoint(pos):
            was_open = dropdown_open[i + 1]
            for k in range(4):
                dropdown_open[k] = False
            dropdown_open[i + 1] = not was_open
            return True
        if dropdown_open[i + 1]:
            filtered_options = [
                o for o in rotor_options if o not in selected_rotors or o == selected_rotors[i]]
            for j, option in enumerate(filtered_options):
                oy = rect.y - (j + 1) * DROPDOWN_H
                opt_rect = pygame.Rect(rect.x, oy, DROPDOWN_W, DROPDOWN_H)
                if opt_rect.collidepoint(pos):
                    selected_rotors[i] = option
                    build_enigma()
                    dropdown_open[i + 1] = False
                    return True
            dropdown_open[i + 1] = False

    return False


async def main():
    global INPUT, OUTPUT, PATH, rotors_locked, plugboard_notice
    global msg_scroll_x, msg_dragging, msg_auto_scroll

    clock = pygame.time.Clock()
    animating = True
    while animating:
        SCREEN.fill("#161616")

        draw_message_bar(SCREEN)

        draw(ENIGMA, PATH, SCREEN, WIDTH, HEIGHT, MARGIN, GAP, BOLD)

        draw_dropdowns(SCREEN)
        draw_rotor_spin_buttons(SCREEN)
        draw_rotor_key_badge(SCREEN)
        draw_plugboard_controls(SCREEN)
        draw_reset_button(SCREEN)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                animating = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if get_reset_button_rect().collidepoint(event.pos):
                    reset_machine()
                elif not handle_message_scroll_down(event.pos) and not rotors_locked:
                    if not handle_dropdown_click(event.pos):
                        if not handle_rotor_spin_click(event.pos):
                            handle_plugboard_click(event.pos)
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                msg_dragging = False
            elif event.type == pygame.MOUSEMOTION:
                if msg_dragging:
                    thumb_rect = get_message_thumb_rect()
                    if thumb_rect:
                        update_scroll_from_thumb_x(event.pos[0] - msg_drag_offset, thumb_rect.width)
                    else:
                        msg_dragging = False
            elif event.type == pygame.MOUSEWHEEL:
                if msg_max_scroll > 0 and msg_box_rect.collidepoint(pygame.mouse.get_pos()):
                    delta = (-event.y + event.x) * 45
                    msg_scroll_x = max(0, min(msg_scroll_x + delta, msg_max_scroll))
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    INPUT += " "
                    OUTPUT += " "
                    msg_auto_scroll = True
                    PB.selected_letter = None
                    plugboard_notice = ""
                    rotors_locked = True
                elif event.key in all_keys_filtered:
                    continue
                elif not (event.mod & (pygame.KMOD_CTRL | pygame.KMOD_ALT | pygame.KMOD_META)):
                    letter = event.unicode.upper()
                    if len(letter) == 1 and "A" <= letter <= "Z":
                        INPUT += letter
                        cipher, PATH = ENIGMA.encipher(letter)
                        OUTPUT += cipher
                        msg_auto_scroll = True
                        PB.selected_letter = None
                        plugboard_notice = ""
                        rotors_locked = True

        clock.tick(60)
        await asyncio.sleep(0)

    pygame.quit()


asyncio.run(main())