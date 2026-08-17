from dotenv import load_dotenv
from google import genai
import os

from memory.memory_long import LongTermMemory


# 加载.env文件
load_dotenv()


# 创建Gemini客户端
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


# 创建长期记忆对象
long_memory = LongTermMemory()


print("Gemini Agent启动")
print("输入 exit 退出")


while True:
    # 用户输入
    user_input = input("\n你：")
    # 退出
    if user_input.lower() == "exit":

        print("退出Agent")

        break
    # ==========================
    # 测试长期记忆保存
    # ==========================

    if user_input.startswith("我叫"):
        # 截取名字
        name = user_input.replace(
            "我叫",
            ""
        )
        # 保存长期记忆
        long_memory.save_memory(
            "name",
            name
        )
        print("已保存你的名字")

    # 获取长期记忆
    memory_data = long_memory.get_memory()

    # 构造发送给Gemini的内容
    prompt = f"""

你是一个智能助手。

这是用户的长期记忆：

{memory_data}


用户当前的问题：

{user_input}

请根据长期记忆回答用户。

"""
    # 调用Gemini
    response = client.models.generate_content(

        model="gemini-flash-latest",

        contents=prompt

    )
    # 获取回答
    answer = response.text
    print("\nAI：")

    print(answer)