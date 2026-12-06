
from pathlib import Path
import unicodedata
import random
import numpy as np
from openpyxl import Workbook


# ---------------------------------
# 1. تعریف الفبای عربی
# ---------------------------------

arabic_alphabet = [
    "ا", "ب", "ج", "د", "ه", "و", "ز", "ح", "ط",
    "ي", "ك", "ل", "م", "ن", "س", "ع", "ف", "ص",
    "ق", "ر", "ش", "ت", "ث", "خ", "ذ", "ض", "ظ",
    "غ", "ء"
]


# ---------------------------------
# 2. ارزش ابجد حروف
# ---------------------------------

abjad_values = {
    "ا": 1, "ب": 2, "ج": 3, "د": 4, "ه": 5, "و": 6,
    "ز": 7, "ح": 8, "ط": 9, "ي": 10, "ك": 20, "ل": 30,
    "م": 40, "ن": 50, "س": 60, "ع": 70, "ف": 80,
    "ص": 90, "ق": 100, "ر": 200, "ش": 300, "ت": 400,
    "ث": 500, "خ": 600, "ذ": 700, "ض": 800, "ظ": 900,
    "غ": 1000
}


# ---------------------------------
# 3. حروف مقطعه سوره‌ها
# ---------------------------------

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


# ---------------------------------
# 4. انتخاب تصادفی ۲۸ سوره
# ---------------------------------

muqattaat_surahs = list(muqattaat.keys())

selected_surahs = random.sample(muqattaat_surahs, 28)

excluded_surah = next(
    surah for surah in muqattaat_surahs
    if surah not in selected_surahs
)

print("سوره کنارگذاشته‌شده:", excluded_surah)

print("سوره‌های انتخاب‌شده:")
print(selected_surahs)


# ---------------------------------
# 5. خواندن فایل قرآن
# ---------------------------------

file_path = Path("data/quran_simple.txt")

with open(file_path, "r", encoding="utf-8") as file:
    text = file.read()

print("نسخه ساده قرآن با موفقیت خوانده شد.")
print("تعداد کاراکترها:", len(text))


# ---------------------------------
# 6. توابع پاک‌سازی متن
# ---------------------------------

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

    return "".join(
        char for char in unicodedata.normalize("NFD", text)
        if unicodedata.category(char) != "Mn"
    )


# ---------------------------------
# 7. شمارش حروف
# ---------------------------------

def count_letters(text):

    counts = {}

    for letter in arabic_alphabet:
        counts[letter] = text.count(letter)

    return counts


# ---------------------------------
# 8. استخراج سوره‌ها
# ---------------------------------

def extract_surahs(text, selected_surahs):

    surah_data = {}

    for surah_number in selected_surahs:
        surah_data[surah_number] = []

    for line in text.splitlines():

        parts = line.strip().split("|", 2)

        if len(parts) != 3:
            continue

        surah_number = int(parts[0])

        if surah_number in surah_data:
            verse_text = parts[2]

            verse_text = normalize_arabic(verse_text)
            verse_text = remove_diacritics(verse_text)

            surah_data[surah_number].append(verse_text)

    return surah_data


# ---------------------------------
# 9. استخراج اطلاعات سوره‌های انتخاب‌شده
# ---------------------------------

all_surahs = selected_surahs + [excluded_surah]
surah_data = extract_surahs(text, all_surahs)

print("سوره‌های استخراج‌شده:", list(surah_data.keys()))
print("تعداد آیات سوره کنارگذاشته‌شده:", len(surah_data[excluded_surah]))

surah_counts = {}

for surah_number in all_surahs:

    full_text = " ".join(surah_data[surah_number])

    surah_counts[surah_number] = count_letters(full_text)


# ---------------------------------
# 10. ساخت فایل Excel
# ---------------------------------

workbook = Workbook()

sheet = workbook.active
sheet.title = "Letter Counts"

sheet.append([
    "Surah Number",
    "Letter",
    "Count"
])

for surah_number in selected_surahs:

    for letter in arabic_alphabet:

        sheet.append([
            surah_number,
            letter,
            surah_counts[surah_number][letter]
        ])

output_path = Path("letter_counts.xlsx")

workbook.save(output_path)

print("فایل Excel با موفقیت ذخیره شد.")


# ---------------------------------
# 11. ساخت ماتریس A
# ---------------------------------

A = []

for surah_number in selected_surahs:

    row = []

    for letter in arabic_alphabet:

        row.append(
            surah_counts[surah_number][letter]
        )

    A.append(row)

A = np.array(A, dtype=float)


# ---------------------------------
# 12. ساخت بردار B
# ---------------------------------

B = []

for surah_number in selected_surahs:

    letters_text = muqattaat[surah_number]

    total = 0

    for letter in letters_text:

        if letter != " ":
            total += abjad_values[letter]

    B.append(total)

B = np.array(B, dtype=float).reshape(-1, 1)


# ---------------------------------
# 13. بررسی ابعاد ماتریس‌ها
# ---------------------------------

print("ابعاد A:", A.shape)
print("ابعاد B:", B.shape)


# ---------------------------------
# 14. محاسبه رتبه و سازگاری
# ---------------------------------

rank_A = np.linalg.matrix_rank(A)

AB = np.hstack((A, B))

rank_AB = np.linalg.matrix_rank(AB)

print("رتبه ماتریس A:", rank_A)
print("رتبه ماتریس افزوده AB:", rank_AB)


# ---------------------------------
# 15. حل دستگاه معادلات
# ---------------------------------

if rank_A == rank_AB:

    print("دستگاه معادلات سازگار است.")

    X0, residuals, rank, singular_values = np.linalg.lstsq(
        A, B, rcond=None
    )

    print("یک جواب مشخص:")
    print(X0)

    print("رتبه محاسبه‌شده:", rank)


    # ---------------------------------
    # 16. محاسبه فضای پوچ با SVD
    # ---------------------------------

    U, S, Vh = np.linalg.svd(A, full_matrices=True)

    null_space_basis = Vh[rank_A:, :].T

    print("پایه فضای پوچ:")
    print(null_space_basis)

    print(
        "تعداد ابعاد فضای پوچ:",
        null_space_basis.shape[1]
    )


    # ---------------------------------
    # 17. بررسی خطاهای محاسباتی
    # ---------------------------------

    error_solution = np.linalg.norm(A @ X0 - B)

    error_null = np.linalg.norm(A @ null_space_basis)

    print("خطای جواب مشخص:", error_solution)

    print("خطای بردار فضای پوچ:", error_null)


else:

    print("دستگاه معادلات ناسازگار است.")


# ---------------------------------
# 18. بررسی بردار B
# ---------------------------------

print("\nبررسی بردار B:")

for i, surah_number in enumerate(selected_surahs):

    print(
        f"سوره {surah_number}: "
        f"{muqattaat[surah_number]} = {B[i, 0]}"
    )



# ==========================================
# آزمایش پیش‌بینی سوره کنارگذاشته‌شده
# ==========================================

# 1. تعیین سوره کنارگذاشته‌شده

excluded_surah = next(
    surah for surah in muqattaat_surahs
    if surah not in selected_surahs
)

print("\nآزمایش سوره کنارگذاشته‌شده")
print("شماره سوره:", excluded_surah)


# 2. ساخت سطر شمارش حروف سوره کنارگذاشته‌شده

a_excluded = np.array([
    surah_counts[excluded_surah][letter]
    for letter in arabic_alphabet
], dtype=float).reshape(1, -1)


# 3. محاسبه مقدار واقعی ابجد حروف مقطعه

letters_text = muqattaat[excluded_surah]

actual_value = sum(
    abjad_values[letter]
    for letter in letters_text
    if letter != " "
)


# 4. پیش‌بینی مقدار ابجد با جواب دستگاه 28 سوره

predicted_value = float((a_excluded @ X0)[0, 0])


# 5. محاسبه اختلاف

error = predicted_value - actual_value


# 6. نمایش نتایج

print("حروف مقطعه:", letters_text)
print("مقدار واقعی ابجد:", actual_value)
print("مقدار پیش‌بینی‌شده:", predicted_value)
print("اختلاف:", error)

if np.isclose(predicted_value, actual_value, atol=1e-8):
    print("نتیجه: پیش‌بینی موفق بود.")
else:
    print("نتیجه: پیش‌بینی با مقدار واقعی برابر نیست.")



    # ==========================================
# آزمایش تمام جواب‌های ممکن برای سوره غایب
# ==========================================

V = null_space_basis

aV = float((a_excluded @ V)[0, 0])

if abs(aV) > 1e-12:

    t = (actual_value - predicted_value) / aV

    X_new = X0 + t * V

    new_prediction = float((a_excluded @ X_new)[0, 0])

    print("\nآزمایش خانواده جواب‌ها")
    print("مقدار aV:", aV)
    print("مقدار t:", t)
    print("پیش‌بینی جدید:", new_prediction)
    print("مقدار واقعی:", actual_value)

else:

    print("\nتغییر t نمی‌تواند پیش‌بینی را تغییر دهد.")



    # ==========================================
# آزمایش خانواده جواب‌ها
# ==========================================

V = null_space_basis

aV = float((a_excluded @ V)[0, 0])

if abs(aV) > 1e-12:

    t = (actual_value - predicted_value) / aV

    X_new = X0 + t * V

    new_prediction = float((a_excluded @ X_new)[0, 0])

    print("\nآزمایش خانواده جواب‌ها")
    print("مقدار aV:", aV)
    print("مقدار t:", t)
    print("پیش‌بینی جدید:", new_prediction)
    print("مقدار واقعی:", actual_value)

else:

    print("\nتغییر t نمی‌تواند پیش‌بینی را تغییر دهد.")


