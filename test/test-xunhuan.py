#多次询问
from dotenv import load_dotenv #导入加载.env的依赖
from google import genai #导入gamini的依赖
import os


load_dotenv() #从env中加载到系统中

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)
#用来获取API Key

print("Gemini聊天机器人启动，输入 exit 退出\n")

#这个是一直进行循环 也就是可以一直问问题 直到用户输入exit后判断条件为假 推出训话
while True:

    user_input = input("你：") #用来接受用户的输入

    if user_input.lower() == "exit": #使用lower的原因是用户无论输入了什么类型的exit 程序会强制转换成小写的exit
        print("退出")
        break
#用户输入exit后推出
    response = client.models.generate_content(
        model="gemini-flash-latest",
        contents=user_input
    )
#核心部分 用户的回答通过模型
    print("\nAI：")
    print(response.text)
    print("-" * 50)