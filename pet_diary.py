import datetime

print("=" * 40)
print(" 宠物日记记录员 ")
print("=" * 40)

while True:
    try:
        pet_name = input("请输入你的宠物名字: ")
        diary_content = input("请输入今天的日记内容: ")

        now = datetime.datetime.now()
        time_str = now.strftime("%Y-%m-%d %H:%M:%S")

        diary_line = f"{time_str} - [{pet_name}]: {diary_content}\n"

        with open("pet_diary.txt", "a", encoding="utf-8") as file:
            file.write(diary_line)

        print("日记已成功保存到 pet_diary.txt！")

    except Exception as e:
        print(f"糟糕！无法写入日记。请检查文件权限或磁盘空间。")
        print(f"   错误详情：{e}")

    while True:
        again = input("\n是否要再写一条日记？(y/n): ")
        if again.lower() == 'y':
            print("-" * 40)
            break
        elif again.lower() == 'n':
            print("\n好的，下次再见！")
            exit()
        else:
            print("请输入 'y' 或 'n'！")