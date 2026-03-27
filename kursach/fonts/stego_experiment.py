import os
import random
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pdfminer.high_level import extract_pages
from pdfminer.layout import LTTextContainer, LTChar


# 1. ПОДГОТОВКА И ШРИФТЫ
def register_fonts():
    """Регистрирует шрифты для генерации PDF"""
    fonts = {
        'Lora-Reg': 'Lora-Regular.ttf',
        'Lora-Bold': 'Lora-Bold.ttf',
        'Rob-Reg': 'Roboto-Regular.ttf',
        'Rob-Bold': 'Roboto-Bold.ttf'
    }
    for name, path in fonts.items():
        if os.path.exists(path):
            pdfmetrics.registerFont(TTFont(name, path))
        else:
            print(f"Ошибка: Шрифт {path} не найден в папке со скриптом!")


# 2. СТЕГАНОГРАФИЧЕСКИЕ ФУНКЦИИ
def text_to_bits(text):
    """Преобразует текст в последовательность бит (8 бит на символ)"""
    return ''.join(format(ord(i), '08b') for i in text)


def bits_to_text(bits):
    """Преобразует биты обратно в текст до первого нулевого байта"""
    chars = []
    for i in range(0, len(bits), 8):
        byte = bits[i:i + 8]
        if len(byte) < 8: break
        val = int(byte, 2)
        if val == 0: break  # Маркер конца сообщения
        chars.append(chr(val))
    return ''.join(chars)


# 3. ГЕНЕРАЦИЯ ТРЕХ ВАРИАНТОВ PDF
def create_test_files(cover_text, secret_msg):
    register_fonts()
    bits = text_to_bits(secret_msg) + '00000000'

    filenames = ["origin.pdf", "stego.pdf", "mixed.pdf"]

    for filename in filenames:
        c = canvas.Canvas(filename)
        x, y = 50, 800
        bit_idx = 0

        for char in cover_text:
            if filename == "origin.pdf":
                font = 'Lora-Reg'
            elif filename == "stego.pdf":
                # Циклическое повторение сообщения
                current_bit = bits[bit_idx % len(bits)]
                font = 'Lora-Bold' if current_bit == '1' else 'Lora-Reg'
                bit_idx += 1
                # --------------------------------------------------
            else:  # mixed.pdf
                font = random.choice(['Lora-Reg', 'Lora-Bold', 'Rob-Reg', 'Rob-Bold'])

            c.setFont(font, 12)
            c.drawString(x, y, char)
            x += c.stringWidth(char, font, 12)

            if x > 520:
                x = 50
                y -= 15
            if y < 50:
                c.showPage()
                y = 800
                x = 50

        c.save()
        print(f" Успешно создан: {filename}")


# 4. АНАЛИЗАТОР И ДЕКОДЕР
def run_full_analysis():
    print(f"\n{'=' * 25} ОТЧЕТ КУРСОВОЙ РАБОТЫ {'=' * 25}")
    files = ["origin.pdf", "stego.pdf", "mixed.pdf"]

    if not os.path.exists("origin.pdf"):
        print("Ошибка: Файлы не созданы. Сначала запустите генерацию.")
        return

    ref_size = os.path.getsize("origin.pdf")

    for filename in files:
        size = os.path.getsize(filename)
        diff = size - ref_size

        fonts_found = set()
        bits_extracted = ""

        # Анализируем каждый символ в PDF
        for page_layout in extract_pages(filename):
            for element in page_layout:
                if isinstance(element, LTTextContainer):
                    for text_line in element:
                        for char in text_line:
                            if isinstance(char, LTChar):
                                f_name = char.fontname
                                fonts_found.add(f_name)
                                # Для стего-файла собираем биты
                                if filename == "stego.pdf":
                                    bits_extracted += "1" if "Bold" in f_name else "0"

        print(f"Файл: {filename}")
        print(f" -> Вес: {size} байт ({'+' + str(diff) if diff > 0 else '0'} байт разницы)")
        print(f" -> Обнаруженные шрифты: {list(fonts_found)}")

        if filename == "stego.pdf":
            decoded = bits_to_text(bits_extracted)
            print(f" -> РЕЗУЛЬТАТ ДЕКОДИРОВАНИЯ: '{decoded}'")
        print("-" * 73)


# ЗАПУСК ЭКСПЕРИМЕНТА
if __name__ == "__main__":
    # Текст-контейнер
    container_text = "The evolution of digital documents led to the creation of PDF. " * 40
    # Наш секрет
    my_secret = "TOP_SECRET_INFO_2024"

    print("1. Генерация файлов...")
    create_test_files(container_text, my_secret)

    print("2. Проведение стеганографического анализа...")
    run_full_analysis()