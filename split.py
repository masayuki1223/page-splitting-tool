import os
import json
from PIL import Image

# 設定読み込み
with open("config.json", "r", encoding="utf-8") as f:
    config = json.load(f)

reading_direction = config.get("reading_direction", "right")
scan_mode = config.get("scan_mode", "spread")
booklet_order = config.get("booklet_order", "normal")
page_orientation = config.get("page_orientation", "↑")
output_folder = config.get("output_folder", "output")

input_dir = os.getcwd()
output_dir = os.path.join(input_dir, output_folder)
os.makedirs(output_dir, exist_ok=True)

extensions = (".jpg", ".jpeg", ".png")

# ① JPG の総数を調べる
files = sorted(os.listdir(input_dir))
image_files = [f for f in files if f.lower().endswith(extensions)]
total_images = len(image_files)

print(f"JPG の総数: {total_images} 枚")

# ② 保存名の行列（rename_list）を作る
#    例： ["1.jpg", "2.jpg", "3.jpg", ...]
rename_list = []
total_pages = total_images * 2

if reading_direction == "right" and scan_mode == "spread":
    # 右開き × 見開き → 2,1,4,3,6,5...
    for i in range(0, total_pages, 2):
        rename_list.append(f"{i+2}.jpg")  # right
        rename_list.append(f"{i+1}.jpg")  # left

elif reading_direction == "right" and scan_mode == "booklet":
    left = 1
    right = total_pages

    while left < right:
        # ブロック1: 前 → 後ろ → 後ろ → 前
        rename_list.append(f"{left}.jpg")      # 前
        left += 1

        rename_list.append(f"{right}.jpg")     # 後ろ
        right -= 1

        rename_list.append(f"{right}.jpg")     # 後ろ
        right -= 1

        rename_list.append(f"{left}.jpg")      # 前
        left += 1

    if booklet_order == "reverse":
        # normal の rename_list ができている前提
        normal_list = rename_list[:]  # コピー

        # reverse 用の新しいリスト
        reverse_list = []

        # 2個ずつのブロックに分ける
        pairs = [normal_list[i:i+2] for i in range(0, len(normal_list), 2)]

        # ブロックを逆順にする
        pairs.reverse()

        # reverse_list に展開
        for p in pairs:
            reverse_list.extend(p)

        rename_list = reverse_list

elif reading_direction == "left" and scan_mode == "booklet":
    left = total_pages
    right = 1

    while right < left:
        # ブロック1: 後ろ → 前 → 前 → 後ろ
        rename_list.append(f"{left}.jpg")     # 後ろ
        left -= 1

        rename_list.append(f"{right}.jpg")      # 前
        right += 1

        rename_list.append(f"{right}.jpg")      # 前
        right += 1

        rename_list.append(f"{left}.jpg")     # 後ろ
        left -= 1

    if booklet_order == "reverse":
        # normal の rename_list ができている前提
        normal_list = rename_list[:]  # コピー

        # reverse 用の新しいリスト
        reverse_list = []

        # 2個ずつのブロックに分ける
        pairs = [normal_list[i:i+2] for i in range(0, len(normal_list), 2)]

        # ブロックを逆順にする
        pairs.reverse()

        # reverse_list に展開
        for p in pairs:
            reverse_list.extend(p)

        rename_list = reverse_list

else:
    # 通常（左開き × 見開き）→ 1,2,3,4...
    for i in range(total_pages):
        rename_list.append(f"{i+1}.jpg")

index = 0

for filename in image_files:
    filepath = os.path.join(input_dir, filename)

    img = Image.open(filepath)
    
    # 画像の向きを補正
    if page_orientation == "←":
        img = img.rotate(-90, expand=True)  # 90度右回転
    elif page_orientation == "→":
        img = img.rotate(90, expand=True)   # 90度左回転

    w, h = img.size

    # spread のときだけ縦横判定
    if scan_mode == "spread" and w <= h:
        # 単ページ → rename_list を使わずに保存
        single_name = f"{index+1}.jpg"
        img.save(os.path.join(output_dir, single_name))

        print(f"{filename} → 単ページ（縦長）と判定 → {single_name} として保存")

        # ページ番号の整合性を保つために 2 進める
        index += 2
        continue

    # ここに来るのは：
    # - spread で横長の画像（見開き）
    # - booklet の画像（常に見開き）
    mid = w // 2

    left_img = img.crop((0, 0, mid, h))
    right_img = img.crop((mid, 0, w, h))

    left_name = rename_list[index]
    index += 1
    right_name = rename_list[index]
    index += 1

    left_img.save(os.path.join(output_dir, left_name))
    right_img.save(os.path.join(output_dir, right_name))

    print(f"{filename} → 分割して {left_name}, {right_name} として保存")

print("すべての画像を処理しました。")
