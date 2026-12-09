
from pathlib import Path


# --------------------------------------------------
# 1. نام سوره‌ها و شماره آن‌ها
# --------------------------------------------------

surah_names = [
    "الفاتحة", "البقرة", "آل عمران", "النساء",
    "المائدة", "الأنعام", "الأعراف", "الأنفال",
    "التوبة", "يونس", "هود", "يوسف",
    "الرعد", "إبراهيم", "الحجر", "النحل",
    "الإسراء", "الكهف", "مريم", "طه",
    "الأنبياء", "الحج", "المؤمنون", "النور",
    "الفرقان", "الشعراء", "النمل", "القصص",
    "العنكبوت", "الروم", "لقمان", "السجدة",
    "الأحزاب", "سبأ", "فاطر", "يس",
    "الصافات", "ص", "الزمر", "غافر",
    "فصلت", "الشورى", "الزخرف", "الدخان",
    "الجاثية", "الأحقاف", "محمد", "الفتح",
    "الحجرات", "ق", "الذاريات", "الطور",
    "النجم", "القمر", "الرحمن", "الواقعة",
    "الحديد", "المجادلة", "الحشر", "الممتحنة",
    "الصف", "الجمعة", "المنافقون", "التغابن",
    "الطلاق", "التحريم", "الملك", "القلم",
    "الحاقة", "المعارج", "نوح", "الجن",
    "المزمل", "المدثر", "القيامة", "الإنسان",
    "المرسلات", "النبأ", "النازعات", "عبس",
    "التكوير", "الانفطار", "المطففين", "الانشقاق",
    "البروج", "الطارق", "الأعلى", "الغاشية",
    "الفجر", "البلد", "الشمس", "الليل",
    "الضحى", "الشرح", "التين", "العلق",
    "القدر", "البينة", "الزلزلة", "العاديات",
    "القارعة", "التكاثر", "العصر", "الهمزة",
    "الفيل", "قريش", "الماعون", "الكوثر",
    "الكافرون", "النصر", "المسد", "الإخلاص",
    "الفلق", "الناس"
]

surahs = {
    number: name
    for number, name in enumerate(surah_names, start=1)
}


# --------------------------------------------------
# 2. تبدیل نام سوره به شماره
# --------------------------------------------------

def get_surah_number(name):

    name = name.strip()
    name = name.strip('"').strip("'").strip()

    for number, surah_name in surahs.items():

        if name == surah_name:
            return number

    return None


# --------------------------------------------------
# 3. خواندن فایل قرآن
# --------------------------------------------------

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


# --------------------------------------------------
# 4. استخراج نوزدهمین کلمه یک آیه
# --------------------------------------------------

def nineteenth_word(verse_text):

    words = verse_text.split()

    if len(words) < 19:
        return None

    return words[18]


# --------------------------------------------------
# 5. پردازش آیات یک سوره
# --------------------------------------------------

def process_surah_nineteenth_word(ayahs, selected_surah):

    results = []

    for ayah in ayahs:

        if ayah["surah_number"] == selected_surah:

            word = nineteenth_word(ayah["verse_text"])

            results.append({
                "verse_number": ayah["verse_number"],
                "nineteenth_word": word
            })

    return results


# --------------------------------------------------
# 6. تابع اصلی برنامه
# --------------------------------------------------
def main():

    print("=" * 50)
    print("سامانه استخراج کلمه نوزدهم آیات قرآن")
    print("=" * 50)

    # دریافت نام سوره
    surah_name = input("نام سوره موردنظر را وارد کنید: ").strip()

    # تبدیل نام سوره به شماره
    selected_surah = get_surah_number(surah_name)

    if selected_surah is None:
        print("نام سوره معتبر نیست!")
        return

    # پیدا کردن فایل قرآن
    base_dir = Path(__file__).resolve().parent

    quran_files = list(base_dir.rglob("quran_simple.txt"))

    if len(quran_files) == 0:
        print("فایل quran_simple.txt پیدا نشد!")
        return

    if len(quran_files) > 1:
        print("چند فایل quran_simple.txt پیدا شد.")
        print("لطفاً فقط یک نسخه از فایل را در پوشه پروژه نگه دارید.")
        return

    file_path = quran_files[0]

    # خواندن اطلاعات قرآن
    ayahs = read_quran(file_path)

    # استخراج کلمه نوزدهم آیات سوره انتخاب‌شده
    results = process_surah_nineteenth_word(
        ayahs,
        selected_surah
    )

    if len(results) == 0:
        print("هیچ آیه‌ای برای این سوره پیدا نشد!")
        return

    # نمایش اطلاعات سوره
    print("\nنام سوره:", surahs[selected_surah])
    print("شماره سوره:", selected_surah)
    print("تعداد آیات سوره:", len(results))

    # جمع‌آوری کلمات نوزدهم
    words = []
    missing_count = 0

    for item in results:

        word = item["nineteenth_word"]

        if word is not None:
            words.append(word)
        else:
            missing_count += 1

    # اتصال کلمات بدون فاصله

    # اتصال کلمات بدون فاصله
    word_string = "".join(words)

    
    print("\nکلمات نوزدهم با جداکننده:")
    print("  ".join(words))

    

    

    # نمایش آمار
    print("\nتعداد کلمات استخراج‌شده:", len(words))
    print("تعداد آیات فاقد کلمه نوزدهم:", missing_count)
    print("تعداد کل حروف رشته:", len(word_string))

    print("\n" + "=" * 50)


if __name__ == "__main__":
    main() 


    
