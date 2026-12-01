# 용어 정리
# 클래스 : 설계도
# 객체/인스턴트 : 설계도로 만든 실물(구워낸 붕어빵)
# 속성 : 객체가 가진 데이터
# 메스드 : 객체가 할 수 있는 동작


class Dog:
    def __init__(
        self, name, age
    ):  # _init_ -> 객체가 태어날 때 자동으로 한번 실행 , self -> 객체 자기 자신
        self.name = name  # s객체의 이름에 name
        self.age = age  # 객체의 나이로 age

    def bark(self):
        print(f"{self.name}:멍멍")
        # 메서드의 첫번째 매개변수는 항상 self


# d = Dog("바둑이", 3)
# print(type(d))
# print(d.name, d.age)
# d.bark()


# class Dog:
#     def __init__(self, name):
#         self.name = name

#     def bark(self):
#         print(f"{self.name}(이)가 짖어요: 멍멍")


# a = Dog("바둑이")
# b = Dog("초코")
# a.bark()
# b.bark()
# print(a.name, b.name)


class Counter:
    def __init__(self):
        self.count = 0

    def increase(self):
        self.count += 1

    def show(self):
        print(f"현재 값: {self.count}")


c = Counter()
c.increase()
c.increase()
c.increase()
c.increase()
c.increase()
c.show()
