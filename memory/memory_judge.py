# MemoryJudge
# 判断：
# 1. 是否需要保存长期记忆
# 2. 是否需要读取长期记忆

import ollama
import json


class MemoryJudge:

    def judge(self, user_input):

        prompt = f"""
你是一个长期记忆判断助手。

你的任务只有两个：

1. 判断用户是否提供了新的、关于自己的长期事实
2. 判断用户是否正在询问、确认、核对、回忆自己的长期信息

必须返回严格JSON：

{{
    "need_save": false,
    "need_memory": false
}}

==================================================
一、need_save
==================================================

只有用户明确陈述一个关于自己的事实时，
need_save 才可以为 true。

例如：

我叫张三
我今年26岁
我住济南
我是Java开发
我会Spring Boot
我喜欢篮球
我喜欢篮球和羽毛球
我的目标是找到8k以上工作

这些属于需要保存的信息：

{{
    "need_save": true,
    "need_memory": false
}}

==================================================
二、非常重要：否定表达绝对不能保存
==================================================

如果用户明确表示“不喜欢”“没有”“不是”“不会”“不住”“没有”等否定信息，
默认不要保存。

例如：

我不喜欢足球
我不喜欢篮球
我没有喜欢足球
我不是Java开发
我不会Redis
我不住北京

都必须：

{{
    "need_save": false,
    "need_memory": false
}}

特别注意：

“我不喜欢足球”

不是：

“我喜欢足球”

禁止把否定句转换成肯定事实。

==================================================
三、need_memory
==================================================

只要用户是在询问、确认、核对、回忆自己的信息，
need_memory 必须为 true。

例如：

我叫什么
我是谁
我多大
我的工作是什么
我的技能有哪些
我的爱好是什么
我住哪里
我喜欢篮球吗
我喜欢足球吗
我是Python开发吗
我会Redis吗
我有没有喜欢篮球
你记得我喜欢什么吗
你记得我的工作吗
你了解我多少

都属于读取长期记忆：

{{
    "need_save": false,
    "need_memory": true
}}

==================================================
四、询问和陈述必须严格区分
==================================================

“我喜欢篮球”

表示用户提供新事实：

{{
    "need_save": true,
    "need_memory": false
}}

“我喜欢篮球吗”

表示用户询问事实：

{{
    "need_save": false,
    "need_memory": true
}}

“我不喜欢足球”

表示用户提供了一个否定事实。

本系统当前不保存否定事实：

{{
    "need_save": false,
    "need_memory": false
}}

“我不喜欢足球吗”

属于询问：

{{
    "need_save": false,
    "need_memory": true
}}

==================================================
五、特别注意不存在的信息
==================================================

如果用户问：

我喜欢足球吗

即使长期记忆里面没有足球，
也必须：

{{
    "need_save": false,
    "need_memory": true
}}

不能因为没有足球就保存足球。

==================================================
六、普通聊天
==================================================

例如：

你好
谢谢
什么是Python
Redis是什么
Docker是什么
什么是人工智能

返回：

{{
    "need_save": false,
    "need_memory": false
}}

==================================================
七、普通计算
==================================================

25 + 35
100加200
50乘2

返回：

{{
    "need_save": false,
    "need_memory": false
}}

如果用户自己的记忆参与计算：

我的年龄加20是多少
我的年龄减5是多少
我的年龄乘2是多少

返回：

{{
    "need_save": false,
    "need_memory": true
}}

==================================================
八、最终判断
==================================================

用户输入：

{user_input}

只返回JSON。

不要解释。
不要输出任何其他文字。
"""

        try:

            response = ollama.chat(
                model="qwen2.5:7b",
                options={
                    "temperature": 0
                },
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            result = response["message"]["content"].strip()

            if "{" in result:
                result = result[result.index("{"):]

            if "}" in result:
                result = result[:result.rindex("}") + 1]

            data = json.loads(result)

            need_save = bool(
                data.get("need_save", False)
            )

            need_memory = bool(
                data.get("need_memory", False)
            )

            # ==================================================
            # 代码层再次拦截否定句
            # ==================================================

            negative_patterns = [
                "我不喜欢",
                "我没有喜欢",
                "我不是",
                "我不会",
                "我不住",
                "我没有",
                "我不擅长",
                "我不熟悉"
            ]

            text = user_input.strip()

            # 如果不是询问句，而是明确否定陈述
            question_words = [
                "吗",
                "么",
                "？",
                "?",
                "是不是",
                "有没有",
                "是否",
                "记得"
            ]

            is_question = any(
                word in text
                for word in question_words
            )

            if (
                not is_question
                and any(
                    pattern in text
                    for pattern in negative_patterns
                )
            ):
                need_save = False
                need_memory = False

            return {
                "need_save": need_save,
                "need_memory": need_memory
            }

        except Exception as e:

            print(
                "\nMemoryJudge异常：",
                e
            )

            return {
                "need_save": False,
                "need_memory": False
            }