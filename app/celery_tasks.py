from typing import List

from celery import Celery
from asgiref.sync import async_to_sync

from app.mail import mail, create_message

celery_client = Celery()

celery_client.config_from_object("app.config")

""" 
Celery 基础知识：
broker 角色: 负责存储待执行的 tasks 一般使用 redis、RabbitMQ
worker 角色: 真正执行任务的进程，持续监听 Broker，有任务就取过来执行。


创建 worker 的命令示例 
    1. 创建 worker: celery -A app.celery_tasks.celery_client worker
    2. 使用 flower 创建一个可视化 web 界面: celery -A app.celery_tasks.celery_client flower 
"""

@celery_client.task()   # 装饰器，使得 send_mail 现在是一个 Celery task 类型的函数
def send_email(recipient: List[str], subject: str, content: str):
    """ 注意，在 Celery task 函数中，不允许运行异步代码，需要将异步函数包装为同步函数，可以使用 asgiref 库进行包装 """

    message = create_message(recipient, subject, content)

    """ 将 mail.send_message 转换为同步函数 """
    async_to_sync(mail.send_message)(message)

    print(f"{" ".join(recipient)} sent successfully.")

