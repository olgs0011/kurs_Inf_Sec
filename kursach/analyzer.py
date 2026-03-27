import os
import fitz


def analyze_stego_file(filename, original_size=None):
    print(f"\n--- Анализ файла: {filename} ---")
    size = os.path.getsize(filename)
    print(f"Размер: {size} байт")

    if original_size:
        overhead = size - original_size
        print(f"Накладные расходы (изменение размера): {overhead} байт ({(overhead / original_size) * 100:.2f}%)")

    doc = fitz.open(filename)
    font_list = []
    char_count = 0

    for page in doc:
        font_list.extend(page.get_fonts())
        char_count += len(page.get_text())

    print(f"Количество встроенных шрифтов: {len(set(font_list))}")
    print(f"Примерная емкость контейнера (битов): {char_count}")
    print(f"Максимальный текст для скрытия: {char_count // 8} символов")
    doc.close()

# analyze_stego_file("stego_output.pdf")