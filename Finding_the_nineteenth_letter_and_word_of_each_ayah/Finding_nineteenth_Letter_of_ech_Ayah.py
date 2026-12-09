
import unicodedata
import csv
from pathlib import Path


# ----------------------------------
# 1. مسیر فایل‌ها
# ----------------------------------

BASE_DIR = Path(__file__).parent

INPUT_FILE = BASE_DIR / "data" / "quran_simple.txt"

OUTPUT_DIR = BASE_DIR / "results"

OUTPUT_FILE = OUTPUT_DIR / "nineteenth_letters.csv"


# ----------------------------------
# 2. دیکشنری نام سوره‌ها
# ----------------------------------

surahs = {
    1: "الفاتحة", 2: "البقرة", 3: "آل عمران",
    4: "النساء", 5: "المائدة", 6: "الأنعام",
    7: "الأعراف", 8: "الأنفال", 9: "التوبة",
    10: "يونس", 11: "هود", 12: "يوسف",
    13: "الرعد", 14: "إبراهيم", 15: "الحجر",
    16: "النحل", 17: "الإسراء", 18: "الكهف",
    19: "مريم", 20: "طه", 21: "الأنبياء",
    22: "الحج", 23: "المؤمنون", 24: "النور",
    25: "الفرقان", 26: "الشعراء", 27: "النمل",
    28: "القصص", 29: "العنكبوت", 30: "الروم",
    31: "لقمان", 32: "السجدة", 33: "الأحزاب",
    34: "سبأ", 35: "فاطر", 36: "يس",
    37: "الصافات", 38: "ص", 39: "الزمر",
    40: "غافر", 41: "فصلت", 42: "الشورى",
    43: "الزخرف", 44: "الدخان", 45: "الجاثية",
    46: "الأحقاف", 47: "محمد", 48: "الفتح",
    49: "الحجرات", 50: "ق", 51: "الذاريات",
    52: "الطور", 53: "النجم", 54: "القمر",
    55: "الرحمن", 56: "الواقعة", 57: "الحديد",
    58: "المجادلة", 59: "الحشر", 60: "الممتحنة",
    61: "الصف", 62: "الجمعة", 63: "المنافقون",
    64: "التغابن", 65: "الطلاق", 66: "التحريم",
    67: "الملك", 68: "القلم", 69: "الحاقة",
    70: "المعارج", 71: "نوح", 72: "الجن",
    73: "المزمل", 74: "المدثر", 75: "القيامة",
    76: "الإنسان", 77: "المرسلات", 78: "النبأ",
    79: "النازعات", 80: "عبس", 81: "التكوير",
    82: "الانفطار", 83: "المطففين", 84: "الانشقاق",
    85: "البروج", 86: "الطارق", 87: "الأعلى",
    88: "الغاشية", 89: "الفجر", 90: "البلد",
    91: "الشمس", 92: "الليل", 93: "الضحى",
    94: "الشرح", 95: "التين", 96: "العلق",
    97: "القدر", 98: "البينة", 99: "الزلزلة",
    100: "العاديات", 101: "القارعة", 102: "التكاثر",
    103: "العصر", 104: "الهمزة", 105: "الفيل",
    106: "قريش", 107: "الماعون", 108: "الكوثر",
    109: "الكافرون", 110: "النصر", 111: "المسد",
    112: "الإخلاص", 113: "الفلق", 114: "الناس"
}


# ----------------------------------
# 3. حذف حرکات و اعراب
# ----------------------------------

def remove_diacritics(text):

    return "".join(
        char for char in unicodedata.normalize("NFD", text)
        if unicodedata.category(char) != "Mn"
    )


# ----------------------------------
# 4. استخراج حروف آیه
# ----------------------------------

def extract_letters(ayah):

    ayah = remove_diacritics(ayah)

    return "".join(
        char for char in ayah
        if char.isalpha()
    )


# ----------------------------------
# 5. استخراج حرف نوزدهم
# ----------------------------------

def nineteenth_letter(ayah):

    letters = extract_letters(ayah)

    if len(letters) >= 19:
        return letters[18]

    return None


# ----------------------------------
# 6. خواندن و استخراج اطلاعات آیات
# ----------------------------------

def read_quran(file_path):

    ayahs = []

    with open(file_path, "r", encoding="utf-8") as file:

        for line in file:

            parts = line.strip().split("|", 2)

            if len(parts) != 3:
                continue

            try:
                surah_number = int(parts[0])
                verse_number = int(parts[1])
            except ValueError:
                continue

            verse_text = parts[2]

            ayahs.append({
                "surah_number": surah_number,
                "verse_number": verse_number,
                "verse_text": verse_text
            })

    return ayahs


# ----------------------------------
# 7. پردازش تمام آیات
# ----------------------------------

def process_quran(ayahs):

    results = []

    for ayah in ayahs:

        surah_number = ayah["surah_number"]
        verse_number = ayah["verse_number"]
        verse_text = ayah["verse_text"]

        letters = extract_letters(verse_text)

        letter = nineteenth_letter(verse_text)

        results.append({
            "surah_number": surah_number,
            "surah_name": surahs.get(surah_number, "نامشخص"),
            "verse_number": verse_number,
            "letter_count": len(letters),
            "nineteenth_letter": letter if letter else "ندارد"
        })

    return results


# ----------------------------------
# 8. ذخیره نتایج در فایل CSV
# ----------------------------------

def save_results(results):

    OUTPUT_DIR.mkdir(exist_ok=True)

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        fieldnames = [
            "surah_number",
            "surah_name",
            "verse_number",
            "letter_count",
            "nineteenth_letter"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(results)

def process_surah(ayahs, selected_surah):

    results = []

    for ayah in ayahs:

        if ayah["surah_number"] == selected_surah:

            letter = nineteenth_letter(ayah["verse_text"])

            results.append({
                "verse_number": ayah["verse_number"],
                "nineteenth_letter": letter
            })

    return results
def build_letter_string(results):
    letters = ""

    for item in results:
        letter = item["nineteenth_letter"]

        if letter:
            letters += letter

    return letters

#--------------------------------------------
# 9.پیدا کردن شماره سوره
# -------------------------------------------        

def get_surah_number(name):
    name.strip().strip('"').strip("'").strip()

    for number, surah_name in surahs.items():

        if surah_name == name:
            return number

    return None






# ----------------------------------
# 10. اجرای برنامه اصلی
# ----------------------------------


def main():

    # 1. دریافت نام سوره
    selected_name = input("نام سوره موردنظر را وارد کنید: ")

    # 2. تبدیل نام سوره به شماره
    selected_surah = get_surah_number(selected_name)

    if selected_surah is None:
        print("نام سوره پیدا نشد.")
        return

    # 3. تعیین مسیر فایل قرآن
    base_dir = Path(__file__).resolve().parent
    quran_path = base_dir / "data/quran_simple.txt"

    # 4. بررسی وجود فایل قرآن
    if not quran_path.exists():
        print("فایل قرآن پیدا نشد:", quran_path)
        return

    # 5. خواندن آیات قرآن
    ayahs = read_quran(quran_path)

    if not ayahs:
        print("هیچ آیه‌ای از فایل قرآن خوانده نشد.")
        return

    # 6. استخراج حروف نوزدهم آیات سوره انتخاب‌شده
    results = process_surah(ayahs, selected_surah)

    if not results:
        print("برای این سوره نتیجه‌ای پیدا نشد.")
        return

    # 7. ساخت رشته پیوسته از حروف نوزدهم
    letter_string = build_letter_string(results)

    # 8. نمایش نام سوره و نتایج
    print("\nنام سوره:", selected_name)
    print("شماره سوره:", selected_surah)
    print("تعداد آیات دارای حرف نوزدهم:", len(results))

    print("\nرشته حاصل از حروف نوزدهم:")
    print(letter_string)

    print("\nتعداد کل حروف رشته:", len(letter_string))


if __name__ == "__main__":
    main()
