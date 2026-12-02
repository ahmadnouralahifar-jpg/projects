from pathlib import Path
import unicodedata 

arabic_alphabet = [
    "ا", "ب", "ت", "ث", "ج", "ح", "خ",
    "د", "ذ", "ر", "ز", "س", "ش", "ص",
    "ض", "ط", "ظ", "ع", "غ", "ف", "ق",
    "ك", "ل", "م", "ن", "ه", "و", "ي"
]

# مسیر پوشه اصلی برنامه
folder = Path(__file__).parent

# مسیر فایل‌ها
simple_file = folder / "data" / "quran_simple.txt"
uthmani_file = folder / "data" / "quran_uthmani.txt"

# خواندن نسخه ساده
with open(simple_file, "r", encoding="utf-8") as file:
    simple_text = file.read()

# خواندن نسخه عثمانی
with open(uthmani_file, "r", encoding="utf-8") as file:
    uthmani_text = file.read()

# نمایش نتایج
print("نسخه ساده قرآن با موفقیت خوانده شد.")
print("تعداد کاراکترها:", len(simple_text))

print("\nنسخه عثمانی قرآن با موفقیت خوانده شد.")
print("تعداد کاراکترها:", len(uthmani_text))

# شماره سوره‌هایی که می‌خواهیم تحلیل کنیم
selected_surahs = [1, 2]

def normalize_arabic(text):

    replacements = {
        "أ": "ا",
        "إ": "ا",
        "آ": "ا",
        "ٱ": "ا"
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    return text


def remove_diacritics(text):

    result = ""

    for char in text:

        if unicodedata.category(char) != "Mn":
            result += char

    return result



def count_letters(text):

    letter_counts = {}

    for letter in arabic_alphabet:
        letter_counts[letter] = 0

    for letter in text:

        if letter in letter_counts:
            letter_counts[letter] += 1

    return letter_counts



# تابع استخراج آیات سوره‌های انتخابی
def extract_surahs(text, selected_surahs):

    surah_data = {}

    for surah_number in selected_surahs:
        surah_data[surah_number] = []

    for line in text.splitlines():

        parts = line.strip().split("|", 2)

        if len(parts) != 3:
            continue

        surah_number = int(parts[0])
        ayah_number = int(parts[1])
        ayah_text = parts[2]

        if surah_number in selected_surahs:
            surah_data[surah_number].append(ayah_text)

    return surah_data






# استخراج از نسخه ساده
simple_data = extract_surahs(
    simple_text,
    selected_surahs
)

# استخراج از نسخه عثمانی
uthmani_data = extract_surahs(
    uthmani_text,
    selected_surahs
)


# نمایش نتایج
print("\nنتیجه استخراج سوره‌ها:")

for surah_number in selected_surahs:

    print("\nشماره سوره:", surah_number)

    print(
        "تعداد آیات نسخه ساده:",
        len(simple_data[surah_number])
    )

    print(
        "تعداد آیات نسخه عثمانی:",
        len(uthmani_data[surah_number])
    )


# دریافت آیات سوره حمد از نسخه ساده
simple_fatiha = " ".join(simple_data[1])

# دریافت آیات سوره حمد از نسخه عثمانی
uthmani_fatiha = " ".join(uthmani_data[1])


# یکسان‌سازی حروف
simple_fatiha = normalize_arabic(simple_fatiha)
uthmani_fatiha = normalize_arabic(uthmani_fatiha)


# حذف حرکات
simple_fatiha = remove_diacritics(simple_fatiha)
uthmani_fatiha = remove_diacritics(uthmani_fatiha)


# شمارش حروف
simple_counts = count_letters(simple_fatiha)
uthmani_counts = count_letters(uthmani_fatiha)


# نمایش نتایج
print("\nشمارش حروف سوره حمد")

for letter in arabic_alphabet:

    print(
        letter,
        simple_counts[letter],
        uthmani_counts[letter]
    )

simple_counts = count_letters(simple_fatiha)
uthmani_counts = count_letters(uthmani_fatiha)


print("\nآزمایش شمارش حروف:")

print("تعداد حروف نسخه ساده:")
print(simple_counts)

print("تعداد حروف نسخه عثمانی:")
print(uthmani_counts)
