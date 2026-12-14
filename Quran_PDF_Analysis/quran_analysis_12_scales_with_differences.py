import os
import csv
import unicodedata
from collections import Counter

import numpy as np
import matplotlib.pyplot as plt


# ============================================================
# Quran letter probability analysis - 12 segmentation scales
# ة is normalized to ه
# ============================================================

INPUT_FILE = (
    r"C:\Users\Mohammad\Documents\GitHub\projects\Quran_Research"
    r"\data\quran.txt"
)
OUTPUT_DIR = (
    r"C:\Users\Mohammad\Documents\GitHub\projects\data_mining"
    r"\data_minig\Quran_PDF_Analysis"
)

ASSUMED_PAGES = 604
UNITS_PER_PAGE = 4
TOTAL_UNITS = ASSUMED_PAGES * UNITS_PER_PAGE

# The exact 12 scales requested by the user.
SCALES = [
    ("کل قرآن", "whole_book", "whole"),
    ("نصف کتاب", "half_book", "half"),
    ("یک‌چهارم کتاب", "quarter_book", "quarter"),
    ("۲۰ صفحه", "20_pages", 80),
    ("۱۰ صفحه", "10_pages", 40),
    ("۵ صفحه", "5_pages", 20),
    ("۴ صفحه", "4_pages", 16),
    ("۳ صفحه", "3_pages", 12),
    ("۲ صفحه", "2_pages", 8),
    ("۱ صفحه", "1_page", 4),
    ("نصف صفحه", "half_page", 2),
    ("یک‌چهارم صفحه", "quarter_page", 1),
]

ARABIC_LETTER_ORDER = list("ابتثجحخدذرزسشصضطظعغفقكلمنهويء")
COLORS = [
    "#3366CC", "#DC3912", "#109618", "#990099", "#FF9900",
    "#0099C6", "#DD4477", "#66AA00", "#B82E2E", "#316395",
    "#994499", "#22AA99",
]


def normalize_letter(char):
    """Normalize Arabic letter variants and discard non-letter marks."""
    if char == "ـ":
        return ""

    if unicodedata.category(char).startswith("M"):
        return ""

    if char in "أإآٱ":
        return "ا"

    if char == "ى":
        return "ي"

    if char in "ؤئ":
        return "ء"

    # Ta marbuta is merged into ha; it is not deleted.
    if char == "ة":
        return "ه"

    if "\u0600" <= char <= "\u06FF" and unicodedata.category(char).startswith("L"):
        return char

    return ""


def extract_letters(file_path):
    result = []
    with open(file_path, "r", encoding="utf-8-sig") as file:
        for line in file:
            parts = line.rstrip("\n").split("|", 2)
            if len(parts) != 3:
                continue
            for char in parts[2]:
                normalized = normalize_letter(char)
                if normalized:
                    result.append(normalized)
    return result


def make_alphabet(letters):
    present = set(letters)
    alphabet = [char for char in ARABIC_LETTER_ORDER if char in present]
    alphabet.extend(sorted(present - set(alphabet)))
    if "ة" in alphabet:
        raise ValueError("Normalization failed: ة must be converted to ه.")
    return alphabet


def probability_vector(block, alphabet):
    counts = Counter(block)
    total = len(block)
    if total == 0:
        return np.zeros(len(alphabet), dtype=float)
    return np.array([counts.get(letter, 0) / total for letter in alphabet], dtype=float)


def split_equal(items, number_of_parts):
    boundaries = np.linspace(0, len(items), number_of_parts + 1, dtype=int)
    return [items[boundaries[i]:boundaries[i + 1]] for i in range(number_of_parts)]


def get_blocks(letters, scale_value, quarter_units):
    if scale_value == "whole":
        return [letters]
    if scale_value == "half":
        return split_equal(letters, 2)
    if scale_value == "quarter":
        return split_equal(letters, 4)

    # Page-equivalent segmentation: 604 pages x 4 quarter-page units.
    unit_boundaries = np.linspace(0, len(letters), TOTAL_UNITS + 1, dtype=int)
    units = [
        letters[unit_boundaries[i]:unit_boundaries[i + 1]]
        for i in range(TOTAL_UNITS)
    ]

    blocks = []
    for start in range(0, len(units), quarter_units):
        selected_units = units[start:start + quarter_units]
        blocks.append([char for unit in selected_units for char in unit])
    return blocks


def save_csv(path, headers, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(headers)
        writer.writerows(rows)


def plot_distribution(alphabet, vector, title, output_path):
    plt.figure(figsize=(14, 6))
    plt.plot(alphabet, vector, marker="o", linewidth=2, markersize=4)
    plt.title(title)
    plt.xlabel("Arabic letter")
    plt.ylabel("Probability")
    plt.grid(True, linestyle="--", alpha=0.35)
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()


def total_variation_distance(vector_a, vector_b):
    # TVD is between 0 and 1; multiply by 100 for percentage.
    return 0.5 * float(np.abs(vector_a - vector_b).sum())


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    letters = extract_letters(INPUT_FILE)
    if not letters:
        raise ValueError("No Arabic letters found. Check INPUT_FILE.")

    alphabet = make_alphabet(letters)
    print("Quran text successfully loaded.")
    print(f"Total letters: {len(letters):,}")
    print(f"Distinct letter categories: {len(alphabet)}")
    print("Normalization check: ة is converted to ه.")

    # For every scale, retain every block's probability vector.
    all_blocks = {}
    all_vectors = {}
    scale_profiles = {}
    scale_metadata = {}

    detailed_rows = []
    summary_rows = []
    histogram_rows = []

    for scale_index, (display_name, slug, scale_value) in enumerate(SCALES):
        blocks = get_blocks(letters, scale_value, scale_value if isinstance(scale_value, int) else None)
        vectors = [probability_vector(block, alphabet) for block in blocks]

        all_blocks[slug] = blocks
        all_vectors[slug] = vectors

        lengths = [len(block) for block in blocks]
        complete_vectors = vectors
        complete_blocks_count = len(blocks)

        # For page sizes, exclude a short final remainder from the scale's
        # representative mean profile, but retain it in detailed records
        # and histograms. Whole/half/quarter have no remainder.
        if isinstance(scale_value, int) and len(blocks) > 1:
            expected_full_units = scale_value
            full_count = TOTAL_UNITS // expected_full_units
            complete_vectors = vectors[:full_count]
            complete_blocks_count = full_count

        if not complete_vectors:
            raise ValueError(f"No complete blocks for {display_name}")

        # Unweighted mean: each complete segment contributes one probability
        # vector. This represents the typical segment at that scale.
        profile = np.mean(np.vstack(complete_vectors), axis=0)
        scale_profiles[slug] = profile
        scale_metadata[slug] = {
            "display_name": display_name,
            "block_count": len(blocks),
            "complete_blocks": complete_blocks_count,
            "min_letters": min(lengths),
            "max_letters": max(lengths),
            "remainder_letters": lengths[-1] if complete_blocks_count < len(blocks) else 0,
        }

        for block_number, (block, vector) in enumerate(zip(blocks, vectors), start=1):
            counts = Counter(block)
            for letter_index, letter in enumerate(alphabet):
                detailed_rows.append([
                    display_name, slug, block_number, len(block), letter,
                    counts.get(letter, 0), float(vector[letter_index])
                ])

        summary_rows.append([
            display_name, slug, len(blocks), complete_blocks_count,
            min(lengths), max(lengths),
            lengths[-1] if complete_blocks_count < len(blocks) else 0
        ])

        # Histograms show the probability of every letter in every segment.
        histogram_values = np.concatenate(vectors)
        plt.figure(figsize=(10, 6))
        plt.hist(
            histogram_values,
            bins=30,
            color=COLORS[scale_index],
            edgecolor="black",
            alpha=0.84,
        )
        plt.title(f"Letter probabilities across segments: {display_name}")
        plt.xlabel("Probability of a letter within one segment")
        plt.ylabel("Frequency")
        plt.grid(axis="y", linestyle="--", alpha=0.3)
        plt.tight_layout()
        plt.savefig(
            os.path.join(OUTPUT_DIR, f"histogram_{slug}.png"),
            dpi=300
        )
        plt.close()

        for value in histogram_values:
            histogram_rows.append([display_name, slug, float(value)])

        # One separate line chart for each of the 12 scales.
        plot_distribution(
            alphabet,
            profile,
            f"Mean letter-probability distribution: {display_name}",
            os.path.join(OUTPUT_DIR, f"distribution_{slug}.png"),
        )

        print(
            f"{display_name}: {len(blocks)} segments; "
            f"letters per segment: {min(lengths)}..{max(lengths)}"
        )

    # 1) Detailed probability of every letter in every segment.
    save_csv(
        os.path.join(OUTPUT_DIR, "all_12_scales_segment_probabilities.csv"),
        ["scale", "scale_id", "segment_number", "segment_letters",
         "letter", "letter_count", "probability"],
        detailed_rows,
    )

    save_csv(
        os.path.join(OUTPUT_DIR, "all_12_scales_summary.csv"),
        ["scale", "scale_id", "number_of_segments", "complete_segments",
         "min_letters_per_segment", "max_letters_per_segment",
         "last_incomplete_segment_letters"],
        summary_rows,
    )

    save_csv(
        os.path.join(OUTPUT_DIR, "histogram_probability_values.csv"),
        ["scale", "scale_id", "letter_probability"],
        histogram_rows,
    )

    # 2) Separate distributions for whole Quran, first half, first quarter.
    first_three = [
        ("کل قرآن", "whole_book"),
        ("نصف کتاب", "half_book"),
        ("یک‌چهارم کتاب", "quarter_book"),
    ]
    for display_name, slug in first_three:
        plot_distribution(
            alphabet,
            scale_profiles[slug],
            f"Letter-probability distribution: {display_name}",
            os.path.join(OUTPUT_DIR, f"separate_distribution_{slug}.png"),
        )

    # Combined line chart for all 12 scales.
    plt.figure(figsize=(16, 8))
    for index, (display_name, slug, _) in enumerate(SCALES):
        plt.plot(
            alphabet,
            scale_profiles[slug],
            marker="o",
            linewidth=1.7,
            markersize=3,
            color=COLORS[index],
            label=display_name,
        )
    plt.title("Comparison of letter-probability distributions: all 12 scales")
    plt.xlabel("Arabic letter")
    plt.ylabel("Mean probability across complete segments")
    plt.grid(True, linestyle="--", alpha=0.3)
    plt.legend(ncol=3, fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "all_12_scales_distribution_comparison.png"), dpi=300)
    plt.close()

    # 3) Pairwise differences between every pair of scale profiles.
    scale_names = [item[1] for item in SCALES]
    display_names = [item[0] for item in SCALES]
    size = len(scale_names)

    tvd_matrix = np.zeros((size, size), dtype=float)
    rmse_matrix = np.zeros((size, size), dtype=float)
    pairwise_rows = []

    for i, slug_a in enumerate(scale_names):
        for j, slug_b in enumerate(scale_names):
            a = scale_profiles[slug_a]
            b = scale_profiles[slug_b]
            tvd = total_variation_distance(a, b)
            rmse = float(np.sqrt(np.mean((a - b) ** 2)))
            tvd_matrix[i, j] = tvd * 100
            rmse_matrix[i, j] = rmse
            if j > i:
                pairwise_rows.append([
                    display_names[i], display_names[j],
                    tvd, tvd * 100, rmse
                ])

    save_csv(
        os.path.join(OUTPUT_DIR, "pairwise_scale_differences.csv"),
        ["scale_1", "scale_2", "total_variation_distance_0_to_1",
         "total_variation_percent", "rmse"],
        pairwise_rows,
    )

    # Heatmap: every scale compared with every other scale.
    fig, ax = plt.subplots(figsize=(12, 10))
    image = ax.imshow(tvd_matrix, cmap="YlOrRd", vmin=0)
    ax.set_xticks(range(size), display_names, rotation=45, ha="right")
    ax.set_yticks(range(size), display_names)
    ax.set_title("Pairwise differences between all 12 scales (TVD %)")
    for i in range(size):
        for j in range(size):
            ax.text(j, i, f"{tvd_matrix[i, j]:.2f}", ha="center", va="center", fontsize=7)
    fig.colorbar(image, ax=ax, label="Total variation distance (%)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUTPUT_DIR, "difference_heatmap_all_12_scales.png"), dpi=300)
    plt.close(fig)

    # Difference from the whole-Quran profile for each of the other scales.
    reference = scale_profiles["whole_book"]
    difference_rows = []
    per_letter_matrix = []

    for display_name, slug, _ in SCALES:
        profile = scale_profiles[slug]
        abs_differences = np.abs(profile - reference)
        tvd = total_variation_distance(profile, reference)
        rmse = float(np.sqrt(np.mean((profile - reference) ** 2)))

        difference_rows.append([display_name, slug, tvd, tvd * 100, rmse])
        for letter, p_scale, p_whole, diff in zip(
            alphabet, profile, reference, abs_differences
        ):
            per_letter_matrix.append([
                display_name, slug, letter, float(p_scale),
                float(p_whole), float(diff)
            ])

    save_csv(
        os.path.join(OUTPUT_DIR, "difference_from_whole_quran.csv"),
        ["scale", "scale_id", "total_variation_distance_0_to_1",
         "total_variation_percent", "rmse"],
        difference_rows,
    )
    save_csv(
        os.path.join(OUTPUT_DIR, "per_letter_difference_from_whole_quran.csv"),
        ["scale", "scale_id", "letter", "scale_probability",
         "whole_quran_probability", "absolute_difference"],
        per_letter_matrix,
    )

    # Bar chart of each scale's overall difference from whole Quran.
    plt.figure(figsize=(13, 6))
    values = [
        total_variation_distance(scale_profiles[slug], reference) * 100
        for slug in scale_names
    ]
    plt.bar(display_names, values, color=COLORS)
    plt.title("Difference of each scale from the whole Quran (TVD %)")
    plt.xlabel("Scale")
    plt.ylabel("Total variation distance (%)")
    plt.xticks(rotation=35, ha="right")
    plt.grid(axis="y", linestyle="--", alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "difference_from_whole_quran.png"), dpi=300)
    plt.close()

    # For each of the 12 scales, show its difference from all other scales.
    for i, (display_name, slug, _) in enumerate(SCALES):
        row_values = tvd_matrix[i]
        plt.figure(figsize=(12, 5))
        plt.bar(display_names, row_values, color=COLORS)
        plt.title(f"Difference of {display_name} from all other scales (TVD %)")
        plt.xlabel("Compared scale")
        plt.ylabel("Total variation distance (%)")
        plt.xticks(rotation=35, ha="right")
        plt.grid(axis="y", linestyle="--", alpha=0.3)
        plt.tight_layout()
        plt.savefig(
            os.path.join(OUTPUT_DIR, f"pairwise_difference_{slug}.png"),
            dpi=300
        )
        plt.close()

    # Heatmap of absolute differences for each letter vs whole Quran.
    letter_diff = np.array([
        np.abs(scale_profiles[slug] - reference)
        for slug in scale_names
    ])
    fig, ax = plt.subplots(figsize=(16, 8))
    image = ax.imshow(letter_diff, aspect="auto", cmap="viridis")
    ax.set_xticks(range(len(alphabet)), alphabet)
    ax.set_yticks(range(size), display_names)
    ax.set_title("Absolute probability difference for each letter vs whole Quran")
    ax.set_xlabel("Arabic letter")
    ax.set_ylabel("Scale")
    fig.colorbar(image, ax=ax, label="Absolute probability difference")
    fig.tight_layout()
    fig.savefig(os.path.join(OUTPUT_DIR, "per_letter_difference_heatmap.png"), dpi=300)
    plt.close(fig)

    # Save the methodology and definitions so results remain interpretable.
    with open(
        os.path.join(OUTPUT_DIR, "analysis_method.txt"),
        "w",
        encoding="utf-8-sig",
    ) as file:
        file.write(
            "NORMALIZATION\n"
            "- ة is converted to ه.\n"
            "- أ، إ، آ، ٱ are converted to ا.\n"
            "- ى is converted to ي.\n"
            "- ؤ and ئ are converted to ء.\n"
            "- Tatweel and Arabic combining marks are removed.\n\n"
            "TWELVE SCALES\n"
            "- Whole book, half book, quarter book.\n"
            "- 20, 10, 5, 4, 3, 2, 1, 1/2, 1/4 page-equivalents.\n"
            "- Page-equivalents assume 604 pages and equal-length text units.\n"
            "- These are not actual printed page boundaries because the source is verse text.\n\n"
            "PROBABILITY PROFILE FOR A SCALE\n"
            "- Compute a probability vector for each segment.\n"
            "- The scale profile is the unweighted mean of the vectors of complete segments.\n"
            "- A final incomplete page-sized segment is retained in detailed data and histograms,\n"
            "  but excluded from the representative mean profile to avoid giving a short remainder\n"
            "  the same weight as a complete segment.\n\n"
            "DIFFERENCE METRICS\n"
            "- Total Variation Distance (TVD) = 0.5 * sum(abs(P_i - Q_i)).\n"
            "- TVD percent = TVD * 100. A value of 0 means identical distributions.\n"
            "- RMSE is also reported as a secondary per-letter difference measure.\n"
            "- Pairwise differences compare the mean probability profiles of every pair of scales.\n"
            "- Difference-from-whole compares each scale profile with the whole-book profile.\n"
        )

    print("\nAnalysis completed successfully.")
    print(f"Total Quran letters: {len(letters):,}")
    print(f"Distinct letter categories: {len(alphabet)}")
    print("Twelve scales analyzed in both probability and segment-based modes.")
    print("Difference metrics: TVD (%) and RMSE.")
    print("Separate charts created for whole Quran, half Quran, and quarter Quran.")
    print(f"\nAll results saved in:\n{OUTPUT_DIR}")


if __name__ == "__main__":
    main()
