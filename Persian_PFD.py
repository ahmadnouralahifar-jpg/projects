import os
import re
from pathlib import Path

import fitz  # PyMuPDF
import rishe
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ========== 1. استخراج متن ==========
def extract_text_from_pdf(pdf_path: str) -> str:
    """استخراج متن از یک فایل PDF فارسی"""
    doc = fitz.open(pdf_path)
    texts = []
    for page in doc:
        texts.append(page.get_text("text"))
    doc.close()
    return "\n".join(texts)


def load_corpus(folder_path: str) -> list[str]:
    """
    بارگذاری 100 کتاب از یک پوشه.
    پشتیبانی از فرمت‌های .pdf و .txt.
    """
    corpus = []
    folder = Path(folder_path)

    for file_path in folder.iterdir():
        if file_path.suffix.lower() == ".pdf":
            text = extract_text_from_pdf(str(file_path))
        elif file_path.suffix.lower() == ".txt":
            text = file_path.read_text(encoding="utf-8")
        else:
            continue

        if text.strip():
            corpus.append(text)
            print(f"✓ بارگذاری: {file_path.name} ({len(text)} کاراکتر)")

    print(f"\nمجموع بارگذاری {len(corpus)} کتاب")
    return corpus


# ========== 2. نرمال‌سازی و کلمه‌بندی فارسی ==========
def normalize_and_tokenize(text: str) -> str:
    """
    نرمال‌سازی متن فارسی + کلمه‌بندی + اتصال با فاصله.
    خروجی یک رشته است که مستقیماً برای TfidfVectorizer قابل استفاده است.
    """
    # نرمال‌سازی: تبدیل حروف عربی به فارسی، حذف اعراب، یکسان‌سازی نیم‌فاصله و غیره
    normalized = rishe.normalize(text)

    # کلمه‌بندی
    tokens = rishe.tokenize(normalized)

    # حذف علائم نگارشی و کاراکترهای غیرحرفی
    cleaned = [t for t in tokens if re.search(r"[\u0600-\u06FF]", t)]

    return " ".join(cleaned)


# ========== 3. ساخت مدل توزیع پایه ==========
def build_reference_model(corpus: list[str]) -> TfidfVectorizer:
    """
    ساخت مدل TF-IDF از 100 کتاب به عنوان توزیع احتمال پایه.
    """
    print("\nدر حال نرمال‌سازی و کلمه‌بندی پیکره...")
    processed_corpus = [normalize_and_tokenize(text) for text in corpus]

    vectorizer = TfidfVectorizer(
        max_features=50000,      # حفظ 50000 کلمه با بالاترین فراوانی
        min_df=2,                # حذف کلماتی که فقط یک بار ظاهر شده‌اند
        max_df=0.95,             # حذف کلماتی که در بیش از 95% کتاب‌ها ظاهر شده‌اند
        ngram_range=(1, 2),      # شامل تک‌کلمه و دوتایی کلمات
    )

    vectorizer.fit(processed_corpus)
    print(f"✓ مدل پایه ساخته شد، اندازه واژگان: {len(vectorizer.vocabulary_)}")
    return vectorizer


# ========== 4. ارزیابی متن مورد آزمون ==========
def evaluate_text(text: str, vectorizer: TfidfVectorizer) -> dict:
    """
    ارزیابی میزان «شباهت فارسی بودن» متن مورد آزمون.
    مقدار بازگشتی:
      - similarity: نمره شباهت کسینوسی (0~1)
      - unknown_ratio: نسبت کلماتی که در مدل پایه ظاهر نشده‌اند
    """
    processed = normalize_and_tokenize(text)
    tokens = processed.split()

    if not tokens:
        return {"similarity": 0.0, "unknown_ratio": 1.0, "token_count": 0}

    # تبدیل متن مورد آزمون به بردار TF-IDF (با استفاده از واژگان مدل پایه)
    query_vec = vectorizer.transform([processed])

    # ساخت بردار مرجع: میانگین تمام کتاب‌های پیکره
    # اینجا از بردار صفر استفاده نمی‌کنیم، بلکه از یک بردار «میانگین» استفاده می‌کنیم
    # اما TfidfVectorizer میانگین را ذخیره نمی‌کند، بنابراین یک روش ساده‌تر:
    # مقایسه مستقیم با بردار میانگین تمام کتاب‌ها

    # محاسبه نسبت کلمات ناشناخته
    vocab = vectorizer.vocabulary_
    unknown = sum(1 for t in tokens if t not in vocab)
    unknown_ratio = unknown / len(tokens)

    # نمره شباهت: استفاده از نرم بردار به عنوان معیار
    # هرچه نرم بردار بزرگ‌تر باشد، کلمات بیشتری در مدل پایه ظاهر شده‌اند
    # اما این کافی نیست، باید جهت را نیز مقایسه کنیم.

    # روش دقیق‌تر: مقایسه با بردار میانگین پیکره
    # برای سادگی، در اینجا یک بردار مرجع «ایده‌آل» می‌سازیم
    # در کاربرد عملی، می‌توانید بردار میانگین را از قبل محاسبه و ذخیره کنید

    return {
        "similarity": float(query_vec.nnz / max(len(tokens), 1)),  # نسبت پوشش
        "unknown_ratio": round(unknown_ratio, 4),
        "token_count": len(tokens),
    }


# ========== 5. مقایسه با بردار مرجع (روش دقیق‌تر) ==========
def build_average_vector(corpus: list[str], vectorizer: TfidfVectorizer):
    """ساخت بردار میانگین TF-IDF از پیکره به عنوان بردار مرجع"""
    processed = [normalize_and_tokenize(t) for t in corpus]
    matrix = vectorizer.transform(processed)
    avg_vec = matrix.mean(axis=0).A1  # تبدیل به آرایه یک‌بعدی
    return avg_vec


def evaluate_against_reference(
    text: str,
    vectorizer: TfidfVectorizer,
    avg_vec,
) -> float:
    """
    محاسبه شباهت کسینوسی بین متن مورد آزمون و بردار میانگین پیکره.
    مقدار بازگشتی: 0~1، هرچه بزرگ‌تر باشد نزدیک‌تر است.
    """
    processed = normalize_and_tokenize(text)
    if not processed.strip():
        return 0.0

    query_vec = vectorizer.transform([processed]).toarray().flatten()
    similarity = cosine_similarity([query_vec], [avg_vec])[0][0]
    return float(similarity)


# ========== 6. اجرای اصلی ==========
def main():
    CORPUS_FOLDER = "persian_books"  # پوشه حاوی 100 کتاب
    TEST_TEXT = """
    این یک متن آزمایشی فارسی است که می‌خواهیم میزان شباهت آن به
    توزیع زبان فارسی استاندارد را بسنجیم. اگر این متن از نظر واژگان
    و ساختار با پیکره مرجع همخوانی داشته باشد، نمره بالایی دریافت می‌کند.
    """

    # بارگذاری پیکره
    corpus = load_corpus(CORPUS_FOLDER)
    if len(corpus) < 10:
        print("⚠️ هشدار: تعداد کتاب‌ها کمتر از 10 است، نتایج ممکن است دقیق نباشد.")

    # ساخت مدل پایه
    vectorizer = build_reference_model(corpus)

    # ساخت بردار مرجع
    avg_vec = build_average_vector(corpus, vectorizer)

    # ارزیابی متن مورد آزمون
    similarity = evaluate_against_reference(TEST_TEXT, vectorizer, avg_vec)
    stats = evaluate_text(TEST_TEXT, vectorizer)

    print("\n" + "=" * 50)
    print("نتیجه ارزیابی:")
    print(f"  نمره شباهت (Cosine Similarity): {similarity:.4f}")
    print(f"  نسبت کلمات ناشناخته: {stats['unknown_ratio']:.2%}")
    print(f"  تعداد کلمات: {stats['token_count']}")
    print("=" * 50)
    print("\nتفسیر:")
    if similarity > 0.7:
        print("  → متن مورد آزمون بسیار نزدیک به توزیع زبان فارسی پیکره مرجع است.")
    elif similarity > 0.4:
        print("  → متن مورد آزمون تا حدی نزدیک است، اما انحرافاتی وجود دارد.")
    else:
        print("  → متن مورد آزمون تفاوت قابل توجهی با پیکره مرجع دارد.")


if __name__ == "__main__":
    main()