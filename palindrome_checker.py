def is_palindrome(s):
    """
    检查字符串 s 是否是回文（忽略大小写和标点符号）
    """
    s = s.lower()

    cleaned = ""
    for ch in s:
        if ch.isalnum():
            cleaned = cleaned + ch

    left = 0
    right = len(cleaned) - 1

    while left < right:
        if cleaned[left] != cleaned[right]:
            return False
        left = left + 1
        right = right - 1

    return True


#测试代码
print("=" * 40)
print("     智能回文检查器测试")
print("=" * 40)

test1 = "A man, a plan, a canal: Panama"
test2 = "race a car"
test3 = "你好好你"
test4 = "hello"

print(f'测试1: "{test1}"')
print(f'结果: {is_palindrome(test1)}')
print()

print(f'测试2: "{test2}"')
print(f'结果: {is_palindrome(test2)}')
print()

print(f'测试3: "{test3}"')
print(f'结果: {is_palindrome(test3)}')
print()

print(f'测试4: "{test4}"')
print(f'结果: {is_palindrome(test4)}')