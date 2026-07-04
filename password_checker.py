def check_password_strength(password):
    """
    检查密码强度，返回 "弱"、"中" 或 "强"
    """

    length = len(password)
    if length < 8:
        return "弱"

    has_lower = False
    has_upper = False
    has_digit = False
    has_special = False

    for ch in password:
        if ch.islower():
            has_lower = True
        elif ch.isupper():
            has_upper = True
        elif ch.isdigit():
            has_digit = True
        else:
            has_special = True

    type_count = 0
    if has_lower:
        type_count = type_count + 1
    if has_upper:
        type_count = type_count + 1
    if has_digit:
        type_count = type_count + 1
    if has_special:
        type_count = type_count + 1

    if type_count == 1:
        return "弱"
    elif type_count >= 3 and length >= 8:
        return "强"
    else:
        return "中"


#测试代码
print("=" * 40)
print("     密码强度检查器测试")
print("=" * 40)

passwords = [
    "12345",
    "abcdefgh",
    "abc123XYZ",
    "Password123!",
    "Password",
    "pass123"
]

for pwd in passwords:
    strength = check_password_strength(pwd)
    print(f'密码: "{pwd}"  →  强度: {strength}')