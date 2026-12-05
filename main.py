
from pathlib import Path
import unicodedata
import random
import numpy as np
from openpyxl import Workbook


# حروف عربی
arabic_alphabet = [
    "ا", "ب", "ت", "ث", "ج", "ح", "خ",
    "د", "ذ", "ر", "ز", "س", "ش", "ص",
    "ض", "ط", "ظ", "ع", "غ", "ف", "ق",
    "ك", "ل", "م", "ن", "ه", "و", "ي",
    "ء"
]


# ارزش ابجد حروف
abjad_values = {
    "ا": 1, "ب": 2, "ج": 3, "د": 4, "ه": 5,
    "و": 6, "ز": 7, "ح": 8, "ط": 9, "ي": 10,
    "ك": 20, "ل": 30, "م": 40, "ن": 50,
    "س": 60, "ع": 70, "ف": 80, "ص": 90,
    "ق": 100, "ر": 200, "ش": 300, "ت": 400,
    "ث": 500, "خ": 600, "ذ": 700, "ض": 800,
    "ظ": 900, "غ": 1000
}


# حروف مقطعه سوره‌ها
muqattaat = {
    2: "الم",
    3: "الم",
    7: "المص",
    10: "الر",
    11: "الر",
    12: "الر",
    13: "المر",
    14: "الر",
    15: "الر",
    19: "كهيعص",
    20: "طه",
    26: "طسم",
    27: "طس",
    28: "طسم",
    29: "الم",
    30: "الم",
    31: "الم",
    32: "الم",
    36: "يس",
    38: "ص",
    40: "حم",
    41: "حم",
    42: "حم عسق",
    43: "حم",
    44: "حم",
    45: "حم",
    46: "حم",
    50: "ق",
    68: "ن"
}


# انتخاب تصادفی ۲۸ سوره از ۲۹ سوره
muqattaat_surahs = list(muqattaat.keys())
selected_surahs = random.sample(muqattaat_surahs, 28)

excluded_surah = list(
    set(muqattaat_surahs) - set(selected_surahs)
)[0]

print("سوره‌های انتخاب‌شده:")
print(selected_surahs)

print("سوره کنارگذاشته‌شده:", excluded_surah)



# مسیر فایل قرآن
folder = Path(__file__).parent
simple_file = folder / "data" / "quran_simple.txt"


# خواندن متن قرآن
with open(simple_file, "r", encoding="utf-8") as file:
    simple_text = file.read()

print("نسخه ساده قرآن با موفقیت خوانده شد.")
print("تعداد کاراکترها:", len(simple_text))


# یکسان‌سازی شکل‌های مختلف الف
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


# حذف اعراب
def remove_diacritics(text):

    result = ""

    for char in text:
        if unicodedata.category(char) != "Mn":
            result += char

    return result


# شمارش حروف
def count_letters(text):

    letter_counts = {}

    for letter in arabic_alphabet:
        letter_counts[letter] = 0

    for letter in text:
        if letter in letter_counts:
            letter_counts[letter] += 1

    return letter_counts


all_surahs = selected_surahs + [excluded_surah]


# استخراج آیات سوره‌های انتخاب‌شده
def extract_surahs(text, all_surahs):

    surah_data = {}

    for surah_number in selected_surahs:
        surah_data[surah_number] = []

    for line in text.splitlines():

        parts = line.strip().split("|", 2)

        if len(parts) != 3:
            continue

        surah_number = int(parts[0])
        ayah_text = parts[2]

        if surah_number in surah_data:
            surah_data[surah_number].append(ayah_text)

    return surah_data


# استخراج اطلاعات سوره‌ها
simple_data = extract_surahs(simple_text, selected_surahs)


# شمارش حروف هر سوره
surah_counts = {}

for surah_number in selected_surahs:

    surah_text = " ".join(simple_data[surah_number])
    surah_text = normalize_arabic(surah_text)
    surah_text = remove_diacritics(surah_text)

    surah_counts[surah_number] = count_letters(surah_text)


# بردار شمارش حروف سوره کنارگذاشته‌شده

X_candidate = np.array(
    [
        surah_counts[excluded_surah][letter]
        for letter in arabic_alphabet
    ],
    dtype=float
)


# محاسبه مقدار پیش‌بینی‌شده برای سوره کنارگذاشته‌شده

predicted_value = float(X_candidate.T @ X0)

# محاسبه مقدار واقعی ابجد حروف مقطعه

letters_text = muqattaat[excluded_surah]

actual_value = sum(
    abjad_values[letter]
    for letter in letters_text
    if letter != " "
)

# محاسبه اختلاف

error = predicted_value - actual_value

print("\nآزمایش سوره کنارگذاشته‌شده:")
print("شماره سوره:", excluded_surah)
print("حروف مقطعه:", letters_text)
print("مقدار واقعی ابجد:", actual_value)
print("مقدار پیش‌بینی‌شده:", predicted_value)
print("اختلاف:", error)

# محاسبه مقدار ابجد حروف مقطعه

letters_text = muqattaat[excluded_surah]

b_excluded = sum(
    abjad_values[letter]
    for letter in letters_text
    if letter != " "
)

# محاسبه حاصل ضرب داخلی شمارش حروف و بردار پیشنهادی

predicted_value = np.dot(X_candidate, X_candidate)

print("\nآزمایش سوره کنارگذاشته‌شده:")
print("شماره سوره:", excluded_surah)
print("حروف مقطعه:", letters_text)
print("مقدار واقعی ابجد:", b_excluded)
print("حاصل ضرب داخلی:", predicted_value)


# ساخت ماتریس A
A = []

for surah_number in selected_surahs:

    row = []

    for letter in arabic_alphabet:
        row.append(surah_counts[surah_number][letter])

    A.append(row)

A = np.array(A, dtype=float)


# ساخت بردار B
B = []

for surah_number in selected_surahs:

    letters_text = muqattaat[surah_number]

    total = 0

    for letter in letters_text:
        if letter != " ":
            total += abjad_values[letter]

    B.append(total)

B = np.array(B, dtype=float).reshape(-1, 1)




# ذخیره شمارش حروف در Excel
workbook = Workbook()
sheet = workbook.active
sheet.title = "Letter Counts"

sheet.append([
    "شماره سوره",
    "حرف",
    "تعداد",
    "تعداد آیات"
])

for surah_number in selected_surahs:

    number_of_ayahs = len(simple_data[surah_number])

    for letter in arabic_alphabet:

        sheet.append([
            surah_number,
            letter,
            surah_counts[surah_number][letter],
            number_of_ayahs
        ])

output_file = folder / "letter_counts.xlsx"
workbook.save(output_file)

print("فایل Excel با موفقیت ذخیره شد.")


# بررسی ابعاد ماتریس‌ها
print("ابعاد A:", A.shape)
print("ابعاد B:", B.shape)

assert A.shape == (28, 29)
assert B.shape == (28, 1)


# محاسبه رتبه ماتریس A
rank_A = np.linalg.matrix_rank(A)


# ساخت ماتریس افزوده
AB = np.hstack((A, B))

rank_AB = np.linalg.matrix_rank(AB)

print("رتبه ماتریس A:", rank_A)
print("رتبه ماتریس افزوده AB:", rank_AB)


# بررسی سازگاری دستگاه
if rank_A == rank_AB:

    print("دستگاه معادلات سازگار است.")

    # محاسبه یک جواب مشخص
    X0, residuals, rank, singular_values = np.linalg.lstsq(
        A, B, rcond=None
    )

    print("یک جواب مشخص:")
    print(X0)

    print("رتبه محاسبه‌شده:", rank)

    # محاسبه فضای پوچ
    U, S, Vh = np.linalg.svd(A, full_matrices=True)

    null_space_basis = Vh[rank_A:, :].T

    print("پایه فضای پوچ:")
    print(null_space_basis)

    print("تعداد ابعاد فضای پوچ:", null_space_basis.shape[1])

    # بررسی صحت محاسبات
    print(
        "خطای جواب مشخص:",
        np.linalg.norm(A @ X0 - B)
    )

    print(
        "خطای بردار فضای پوچ:",
        np.linalg.norm(A @ null_space_basis)
    )

else:

    print("دستگاه معادلات ناسازگار است.")


# نمایش مقادیر بردار B
print("\nبررسی بردار B:")

for i, surah_number in enumerate(selected_surahs):

    letters = muqattaat[surah_number]
    value = int(B[i, 0])

    print(f"سوره {surah_number}: {letters} = {value}")

    # ساخت بردار شمارش حروف سوره کنارگذاشته‌شده

X_candidate = np.array(
    [
        surah_counts[excluded_surah][letter]
        for letter in arabic_alphabet
    ],
    dtype=float
).reshape(-1, 1)
