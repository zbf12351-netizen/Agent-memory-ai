import ollama
import json


class MemoryExtractor:

    def __init__(self):
        pass


    def extract(self, user_input):

        prompt = f"""
你是一个用户长期记忆提取助手。

任务：

从用户输入中提取可以长期保存的、
用户明确表达的个人信息。

==================================================
重要规则
==================================================

1. 只能保存用户明确表达的信息。
2. 禁止猜测。
3. 禁止编造。
4. 否定表达不要转换成肯定信息。
5. 如果用户说“不喜欢某东西”，不能提取成喜欢。
6. 如果用户说“不是某职业”，不能提取成该职业。
7. 如果用户说“不会某技术”，不能提取成会该技术。
8. 如果用户是在提问，而不是陈述事实，不要保存。
9. 如果没有可以保存的信息，返回空JSON：{{}}

==================================================
禁止保存的例子
==================================================

用户：

我不喜欢足球

返回：

{{}}

用户：

我不喜欢篮球

返回：

{{}}

用户：

我不是Java开发

返回：

{{}}

用户：

我不会Redis

返回：

{{}}

用户：

我喜欢足球吗

返回：

{{}}

用户：

我是Python开发吗

返回：

{{}}

==================================================
允许字段
==================================================

name：
用户姓名

age：
年龄，只返回数字

job：
职业

city：
所在城市

hobby：
用户兴趣，必须是数组

skill：
用户技能，必须是数组

goal：
用户长期目标

==================================================
示例
==================================================

用户：
我叫张三

返回：

{{
    "name": "张三"
}}

用户：
我今年21岁

返回：

{{
    "age": 21
}}

用户：
我住济南

返回：

{{
    "city": "济南"
}}

用户：
我是Python开发

返回：

{{
    "job": "Python开发"
}}

用户：
我会Spring Boot和Redis

返回：

{{
    "skill": [
        "Spring Boot",
        "Redis"
    ]
}}

用户：
我喜欢篮球和羽毛球

返回：

{{
    "hobby": [
        "篮球",
        "羽毛球"
    ]
}}

用户：
我的目标是找到8k以上工作

返回：

{{
    "goal": "找到8k以上工作"
}}

==================================================
用户输入
==================================================

{user_input}

只返回JSON。
不要解释。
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

            result = response["message"]["content"]

            result = result.replace(
                "```json",
                ""
            )

            result = result.replace(
                "```",
                ""
            )

            result = result.strip()

            if "{" in result:
                result = result[result.index("{"):]

            if "}" in result:
                result = result[:result.rindex("}") + 1]

            data = json.loads(result)

            # ==================================================
            # 代码层再次过滤否定句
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

            if any(
                pattern in user_input
                for pattern in negative_patterns
            ):

                return {}

            return data

        except Exception as e:

            print(
                "MemoryExtractor解析失败：",
                e
            )

            return {}