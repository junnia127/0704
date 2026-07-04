import random

print("=" * 30)
print("     石头剪刀布游戏")
print("=" * 30)
print("0: 石头")
print("1: 剪刀")
print("2: 布")
print("=" * 30)

player = input("请输入你的出拳（0-石头，1-剪刀，2-布）：")
player = int(player)  # 转换成数字

computer = random.randint(0, 2)

fist = ["石头", "剪刀", "布"]
print(f"\n玩家出拳：{fist[player]}")
print(f"电脑出拳：{fist[computer]}")

if player == computer:
    result = "平局"
elif (player == 0 and computer == 1) or \
     (player == 1 and computer == 2) or \
     (player == 2 and computer == 0):
    result = "玩家赢"
else:
    result = "电脑赢"

print(f"\n结果：{result}")