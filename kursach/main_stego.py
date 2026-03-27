import os
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Регистрация шрифтов
FONT_PATH = "fonts/"
pdfmetrics.registerFont(TTFont('Lora-Reg', os.path.join(FONT_PATH, 'Lora-Regular.ttf')))
pdfmetrics.registerFont(TTFont('Lora-Bold', os.path.join(FONT_PATH, 'Lora-Bold.ttf')))


def text_to_bits(text):
    """Переводит строку в последовательность 0 и 1 (8 бит на символ)"""
    return ''.join(format(ord(i), '08b') for i in text)


def create_stego_pdf(output_name, secret_text, cover_text):
    c = canvas.Canvas(output_name)
    bits = text_to_bits(secret_text)

    x, y = 50, 750
    bit_index = 0

    for char in cover_text:
        # Условие внедрения: меняем шрифт только у определенных букв (например, 'o' или 'e')
        # или вообще у всех букв подряд, пока не кончатся биты.
        if bit_index < len(bits):
            current_font = 'Lora-Bold' if bits[bit_index] == '1' else 'Lora-Reg'
            bit_index += 1
        else:
            current_font = 'Lora-Reg'

        c.setFont(current_font, 12)
        c.drawString(x, y, char)

        # Шаг вправо в зависимости от ширины символа
        x += c.stringWidth(char, current_font, 12)

        if x > 500:  # Перенос строки
            x = 50
            y -= 20

    c.save()
    print(f"Файл {output_name} создан. Использовано бит: {bit_index}")


# Запуск
cover = "This is a sample text for my university coursework about PDF steganography."
create_stego_pdf("stego_output.pdf", "Secret", cover)