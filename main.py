
from pathlib import Path

folder = Path(__file__).parent

print("مسیر پوشه اصلی:")
print(folder)

print("\nفایل‌ها و پوشه‌های موجود:")

for item in folder.iterdir():
    print(item.name)

    data_folder = folder / "data"

print("\nمحتویات پوشه data:")

for item in data_folder.iterdir():
    print(item.name)