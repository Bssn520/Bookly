from faker import Faker

import random

fake = Faker('zh_CN')

publishers = [
    "机械工业出版社", "人民邮电出版社", "清华大学出版社",
    "电子工业出版社", "中信出版社", "商务印书馆",
    "北京大学出版社", "科学出版社", "上海文艺出版社",
    "译林出版社"
]

def generate_books():
    return {
        "title": fake.catch_phrase(),
        "author": fake.name(),
        "publisher": random.choice(publishers),
        "published_date": fake.date_between(start_date="-10y", end_date="-2y").strftime("%Y-%m-%d"),
        "page_count": random.randint(100, 800),
        "language": random.choice(["中文", "英语", "日语", "法语", "德语"])
    }