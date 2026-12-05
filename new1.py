from pathlib import Path
import unicodedata 
from openpyxl import Workbook
import random
import numpy as np


arabic_alphabet = [
    "ا", "ب", "ت", "ث", "ج", "ح", "خ",
    "د", "ذ", "ر", "ز", "س", "ش", "ص",
    "ض", "ط", "ظ", "ع", "غ", "ف", "ق",
    "ك", "ل", "م", "ن", "ه", "و", "ي",
    "ء"
]

abjad_values = {
    "ا": 1,
    "ب": 2,
    "ج": 3,
    "د": 4,
    "ه": 5,
    "و": 6,
    "ز": 7,
    "ح": 8,
    "ط": 9,
    "ي": 10,
    "ك": 20,
    "ل": 30,
    "م": 40,
    "ن": 50,
    "س": 60,
    "ع": 70,
    "ف": 80,
    "ص": 90,
    "ق": 100,
    "ر": 200,
    "ش": 300,
    "ت": 400,
    "ث": 500,
    "خ": 600,
    "ذ": 700,
    "ض": 800,
    "ظ": 900,
    "غ": 1000
}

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



#لیست سوره های  مقطعه
muqattaat_surahs = [
    2, 3, 7, 10, 11, 12, 13, 14, 15,
    19, 20, 26, 27, 28, 29, 30, 31,
    32, 36, 38, 40, 41, 42, 43, 44,
    45, 46, 50, 68
]

#انتخاب تصادفی 28 سوره از 29 سوره مقطعه
selected_surahs = random.sample(muqattaat_surahs, 28)
print("سوره‌های انتخاب‌شده:")
print(selected_surahs)


print(len(muqattaat_surahs))
print(len(selected_surahs))
print(len(set(selected_surahs)))

# مسیر پوشه اصلی برنامه
folder = Path(__file__).parent

# مسیر فایل‌ها
simple_file = folder / "data" / "quran_simple.txt"


# خواندن نسخه ساده
with open(simple_file, "r", encoding="utf-8") as file:
    simple_text = file.read()



# نمایش نتایج
print("نسخه ساده قرآن با موفقیت خوانده شد.")
print("تعداد کاراکترها:", len(simple_text))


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

surah_counts = {}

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
    surah_text = " ".join(simple_data[surah_number])
    surah_text = normalize_arabic(surah_text)
    surah_text = remove_diacritics(surah_text)
    counts = count_letters(surah_text)
    surah_counts[surah_number] = counts


A = []

for surah_number in selected_surahs:

    row = []

    for letter in arabic_alphabet:

        row.append(surah_counts[surah_number][letter])

    A.append(row)
A = np.array(A, dtype=float)
    

for surah_number in selected_surahs:

    number_of_ayahs = len(simple_data[surah_number])

    for letter in arabic_alphabet:

        count = surah_counts[surah_number][letter]

        sheet.append([
            surah_number,
            letter,
            count,
            number_of_ayahs
        ])



output_file = folder / "letter_counts.xlsx"

workbook.save(output_file)

print("فایل Excel با موفقیت ذخیره شد.")

B = []

for surah_number in selected_surahs:

    letters_text = muqattaat[surah_number]

    total = 0

    for letter in letters_text:

        if letter != " ":
            total += abjad_values[letter]

    B.append(total)
B = np.array(B, dtype=float)
B = B.reshape(-1, 1)

rank_A = np.linalg.matrix_rank(A)

print("رتبه ماتریس A:", rank_A)



# ساخت ماتریس افزوده
AB = np.hstack((A, B))

# نمایش ابعاد ماتریس افزوده
print("ابعاد ماتریس افزوده:", AB.shape)

# محاسبه رتبه ماتریس افزوده
rank_AB = np.linalg.matrix_rank(AB)

print("رتبه ماتریس A:", rank_A)
print("رتبه ماتریس افزوده AB:", rank_AB)



#محاسبه یک جواب مشخص
X0, residuals, rank, singular_values = np.linalg.lstsq(A, B, rcond=None)

print("یک جواب مشخص:")
print(X0)

print("رتبه محاسبه‌شده:", rank)


#محاسبه بردار پوچ
U, S, Vh = np.linalg.svd(A, full_matrices=True)

V = Vh[-1, :].reshape(-1, 1)

print("بردار فضای پوچ:")
print(V)

#بررسی صحت جوابها
print("خطای جواب مشخص:")
print(np.linalg.norm(A @ X0 - B))

print("خطای بردار فضای پوچ:")
print(np.linalg.norm(A @ V))


print("\nبررسی بردار B:")

for i, surah_number in enumerate(selected_surahs):

    letters = muqattaat[surah_number]

    value = int(B[i, 0])

    print(
        f"سوره {surah_number}: "
        f"{letters} = {value}"
    )

print("سوره‌های انتخاب‌شده:")
print(selected_surahs)

print("ابعاد A:", A.shape)
print("ابعاد B:", B.shape)

assert A.shape == (28, 29)
assert B.shape == (28, 1)
print("ساخت ماتریس‌ها با موفقیت انجام شد.")
# تبدیل ماتریس ضرایب
A_matrix = np.array(A, dtype=float)

# تبدیل بردار سمت راست
B_vector = np.array(B, dtype=float)

# بررسی ابعاد
print("ابعاد ماتریس A:", A_matrix.shape)

print("ابعاد بردار B:", B_vector.shape)

print("ماتریس A:")
print(A_matrix)

print("بردار B:")
print(B_vector)

print(A_matrix.shape)
print(B_vector.shape)