def sort_students(students, sort_key):
    """
    根据指定的键对学生列表进行排序
    sort_key: 'name', 'age' 或 'score'
    """
    return sorted(students, key=lambda student: student[sort_key])
def sort_students_advanced(students):
    return sorted(students, key=lambda s: (-s['score'], s['age']))


#测试代码
print("=" * 50)
print(" 学生成绩排序系统 ")
print("=" * 50)

students_list = [
    {'name': 'Alice', 'age': 20, 'score': 85},
    {'name': 'Bob', 'age': 22, 'score': 92},
    {'name': 'Charlie', 'age': 20, 'score': 88},
    {'name': 'David', 'age': 21, 'score': 85},
]
print("\n原始学生数据：")
for student in students_list:
    print(f"  姓名: {student['name']}, 年龄: {student['age']}, 成绩: {student['score']}")

print("\n" + "=" * 50)
print("按成绩从低到高排序：")
sorted_by_score = sort_students(students_list, 'score')
for student in sorted_by_score:
    print(f"  姓名: {student['name']}, 年龄: {student['age']}, 成绩: {student['score']}")

print("\n" + "=" * 50)
print("按姓名字母顺序排序：")
sorted_by_name = sort_students(students_list, 'name')
for student in sorted_by_name:
    print(f"  姓名: {student['name']}, 年龄: {student['age']}, 成绩: {student['score']}")

print("\n" + "=" * 50)
print("按年龄从小到大排序：")
sorted_by_age = sort_students(students_list, 'age')
for student in sorted_by_age:
    print(f"  姓名: {student['name']}, 年龄: {student['age']}, 成绩: {student['score']}")

print("\n" + "=" * 50)
print("进阶挑战 - 复合排序（成绩高→低，成绩相同按年龄小→大）：")
advanced_sorted = sort_students_advanced(students_list)
for student in advanced_sorted:
    print(f"  姓名: {student['name']}, 年龄: {student['age']}, 成绩: {student['score']}")