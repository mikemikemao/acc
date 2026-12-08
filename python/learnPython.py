
name: str = "pirate"
age: int = 30
height: float = 1.75
is_dev: bool = True
nothing = None          # 空值

print(type(name), type(age), type(height), type(is_dev), type(nothing))
print(f"{name} / {age} / {height:.2f} / {is_dev}")

# 类型转换
print(int("42"), float("3.14"), str(123), bool(0), bool(""))