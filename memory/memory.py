#一个专门用来记东西的小管家
class Memory:
# 专门创建memory的类 用来存储用户的输入和AI的输出 用于上下文
    def __init__(self):
        self.history = []
#进行初始化 给他创建一个空的盒子
# history
#   []
#---------------------------
#保存用户的消息
    def add_user_message(self, message):
#定义一个添加用户消息的方法 add_user_message
#将外来的message通过固定的格式传入到self中的history列表中
        self.history.append({
            "role": "user",
            "parts": [
                {
                    "text": message
                }
            ]
        })


    def add_ai_message(self, message):

        self.history.append({
            "role": "model",
            "parts": [
                {
                    "text": message
                }
            ]
        })


    def get_history(self):

        return self.history