import ollama
import json


class MemoryAnswer:

    def __init__(self):

        self.model = "qwen2.5:7b"

    # ==================================================
    # 主回答
    # ==================================================

    def answer(
        self,
        user_input,
        memory_data
    ):

        # ==================================================
        # 具体事实查询
        # ==================================================

        if (
            isinstance(
                memory_data,
                dict
            )
            and
            memory_data.get(
                "_fact_query"
            )
        ):

            return self.answer_specific_fact(
                user_input,
                memory_data
            )

        if not memory_data:

            return "我目前还不知道相关信息。"

        # ==================================================
        # 去掉内部字段
        # ==================================================

        normal_memory = {

            key: value

            for key, value in memory_data.items()

            if not str(key).startswith("_")
        }

        # ==================================================
        # 单字段直接回答
        # ==================================================

        if len(normal_memory) == 1:

            key, value = next(
                iter(
                    normal_memory.items()
                )
            )

            direct_answer = (
                self.direct_answer(
                    key,
                    value
                )
            )

            if direct_answer:

                return direct_answer

        # ==================================================
        # 综合问题
        # ==================================================

        memory_json = json.dumps(
            normal_memory,
            ensure_ascii=False,
            indent=2
        )

        prompt = f"""
你是用户的私人AI助手。

用户问题：

{user_input}

用户相关信息：

{memory_json}

请直接回答用户。

规则：

1. 只能使用提供的信息。
2. 不允许猜测。
3. 不允许编造。
4. 使用“你”称呼用户。
5. 简洁自然。
6. 不要提及系统。
7. 不要提及Agent。
8. 不要提及Memory。
9. 不要提及Router。
10. 不要提及embedding。
11. 如果信息中没有答案，就明确说目前不知道。
12. 不要根据相似信息推断用户没有明确表达的事实。

只输出最终答案。
"""

        try:

            response = ollama.chat(

                model=self.model,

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

            return response[
                "message"
            ][
                "content"
            ].strip()

        except Exception as e:

            print(
                "\nMemoryAnswer异常："
            )

            print(e)

            return self.general_answer(
                normal_memory
            )

    # ==================================================
    # 具体事实回答
    # ==================================================

    def answer_specific_fact(
        self,
        user_input,
        memory_data
    ):

        key = memory_data.get(
            "_fact_key"
        )

        target = memory_data.get(
            "_fact_value"
        )

        exists = memory_data.get(
            "_fact_exists",
            False
        )

        status = memory_data.get(
            "_fact_status",
            "unknown"
        )

        source = memory_data.get(
            "_fact_source"
        )

        # ==================================================
        # Hobby
        # ==================================================

        if key == "hobby":

            if exists:

                return (
                    f"是的，你喜欢{target}。"
                )

            return (
                f"你没有告诉过我你喜欢{target}。"
            )

        # ==================================================
        # Skill
        # ==================================================

        if key == "skill":

            # ------------------------------------------
            # 直接事实
            # ------------------------------------------

            if status == "direct":

                return (
                    f"是的，你的相关信息中有{target}。"
                )

            # ------------------------------------------
            # 技术生态推理
            # ------------------------------------------

            if status == "inferred":

                if source:

                    return (
                        f"根据你记录的{source}信息，"
                        f"可以认为你有{target}相关经验。"
                    )

                return (
                    f"根据你记录的相关技术信息，"
                    f"可以认为你有{target}相关经验。"
                )

            # ------------------------------------------
            # 未知
            # ------------------------------------------

            return (
                f"你没有告诉过我相关的{target}信息。"
            )

        # ==================================================
        # 其他具体事实
        # ==================================================

        if exists:

            return (
                f"是的，你的相关信息中有{target}。"
            )

        return (
            f"你没有告诉过我相关的{target}信息。"
        )

    # ==================================================
    # 单字段直接回答
    # ==================================================

    def direct_answer(
        self,
        key,
        value
    ):

        if isinstance(
            value,
            dict
        ):

            value = value.get(
                "value"
            )

        if value is None:

            return None

        # ==================================================
        # 姓名
        # ==================================================

        if key == "name":

            return f"你叫{value}。"

        # ==================================================
        # 年龄
        # ==================================================

        if key == "age":

            return f"你今年{value}岁。"

        # ==================================================
        # 工作
        # ==================================================

        if key == "job":

            return f"你的工作是{value}。"

        # ==================================================
        # 城市
        # ==================================================

        if key == "city":

            return f"你住在{value}。"

        # ==================================================
        # 技能
        # ==================================================

        if key == "skill":

            if isinstance(
                value,
                list
            ):

                text = "、".join(
                    str(item)
                    for item in value
                )

            else:

                text = str(value)

            return (
                f"你的技能包括：{text}。"
            )

        # ==================================================
        # 爱好
        # ==================================================

        if key == "hobby":

            if isinstance(
                value,
                list
            ):

                text = "、".join(
                    str(item)
                    for item in value
                )

            else:

                text = str(value)

            return (
                f"你的爱好是：{text}。"
            )

        # ==================================================
        # 目标
        # ==================================================

        if key == "goal":

            return (
                f"你的目标是：{value}。"
            )

        return None

    # ==================================================
    # 兜底
    # ==================================================

    def general_answer(
        self,
        memory_data
    ):

        parts = []

        for key, value in memory_data.items():

            if isinstance(
                value,
                dict
            ):

                value = value.get(
                    "value"
                )

            if key == "name":

                parts.append(
                    f"你叫{value}"
                )

            elif key == "age":

                parts.append(
                    f"今年{value}岁"
                )

            elif key == "job":

                parts.append(
                    f"从事{value}"
                )

            elif key == "city":

                parts.append(
                    f"住在{value}"
                )

            elif key == "skill":

                if isinstance(
                    value,
                    list
                ):

                    value = "、".join(
                        str(x)
                        for x in value
                    )

                parts.append(
                    f"掌握{value}"
                )

            elif key == "hobby":

                if isinstance(
                    value,
                    list
                ):

                    value = "、".join(
                        str(x)
                        for x in value
                    )

                parts.append(
                    f"爱好是{value}"
                )

            elif key == "goal":

                parts.append(
                    f"目标是{value}"
                )

        if not parts:

            return (
                "我目前还不知道相关信息。"
            )

        return (
            "；".join(parts)
            + "。"
        )