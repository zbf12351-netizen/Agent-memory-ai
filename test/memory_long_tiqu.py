import ollama

from memory.memory_long import LongTermMemory
from memory.memory_extract import MemoryExtractor
from memory.memory_judge import MemoryJudge
from memory.memory_retrieval import MemoryRetrieval
from memory.memory_update import MemoryUpdate
from memory.memory_formatter import MemoryFormatter
from memory.memory_filter import MemoryFilter
from memory.memory_profile import MemoryProfile


# ==================================================
# 创建长期记忆
# ==================================================

long_memory = LongTermMemory(
    user_id="001"
)


# ==================================================
# 创建模块
# ==================================================

judge = MemoryJudge()

extractor = MemoryExtractor()

retrieval = MemoryRetrieval()

update = MemoryUpdate()

formatter = MemoryFormatter()

memory_filter = MemoryFilter()

profile = MemoryProfile()


# ==================================================
# Agent启动
# ==================================================

print("\nOllama Agent启动")

print("输入 exit 退出")


# ==================================================
# 主循环
# ==================================================

while True:

    # ==================================================
    # 用户输入
    # ==================================================

    user_input = input(
        "\n你："
    ).strip()

    if not user_input:

        continue

    if user_input.lower() == "exit":

        print(
            "退出Agent"
        )

        break

    # ==================================================
    # 1. 判断记忆行为
    # ==================================================

    judge_result = judge.judge(
        user_input
    )

    # 防止模型返回异常
    if not isinstance(
            judge_result,
            dict
    ):

        judge_result = {
            "need_save": False,
            "need_memory": False
        }

    need_save = bool(
        judge_result.get(
            "need_save",
            False
        )
    )

    need_memory = bool(
        judge_result.get(
            "need_memory",
            False
        )
    )

    print(
        "\n记忆判断："
    )

    print(
        judge_result
    )

    # ==================================================
    # 2. 提取长期记忆
    # ==================================================

    new_memory = {}

    if need_save:

        try:

            new_memory = extractor.extract(
                user_input
            )

        except Exception as e:

            print(
                "记忆提取失败：",
                e
            )

            new_memory = {}

        # 过滤
        new_memory = (
            memory_filter.filter(
                new_memory
            )
        )

    print(
        "\n提取到的记忆："
    )

    print(
        new_memory
    )

    # ==================================================
    # 3. 保存长期记忆
    # ==================================================

    if new_memory:

        old_memory = (
            long_memory.get_memory(
                apply_decay=False
            )
        )

        for key, value in (
            new_memory.items()
        ):

            update_result = (
                update.update(
                    old_memory,
                    {
                        key: value
                    }
                )
            )

            action = update_result.get(
                key,
                "replace"
            )

            print(
                "\n记忆更新方式："
            )

            print(
                {
                    key: action
                }
            )

            long_memory.save_memory(
                key,
                value,
                action
            )

# ==================================================
# 4. 获取最新长期记忆
# ==================================================

    all_memory = long_memory.get_memory()

    print("\n全部长期记忆：")

    simple_memory = {}

    for key, value in all_memory.items():

       if isinstance(value, dict) and "value" in value:

         simple_memory[key] = value["value"]

       else:

           simple_memory[key] = value

    print(simple_memory)
    # ==================================================
    # 5. 构建用户画像
    # ==================================================

    user_profile = (
        profile.build_profile(
            all_memory
        )
    )

    print(
        "\n用户画像："
    )

    print(
        user_profile
    )

    # ==================================================
    # 6. 检索记忆
    # ==================================================

    memory_data = {}

    if need_memory:

        memory_data = (
            retrieval.retrieve(
                user_input,
                all_memory,
                top_k=3
            )
        )

        # ==================================================
        # 增加访问次数
        # ==================================================

        if memory_data:

            long_memory.increase_access(
                list(
                    memory_data.keys()
                )
            )

        # ==================================================
        # 格式化
        # ==================================================

        memory_data = (
            formatter.format(
                memory_data
            )
        )

    print(
        "\n本次使用记忆："
    )

    print(
        memory_data
    )

    # ==================================================
    # 7. Prompt
    # ==================================================

    prompt = f"""
你是用户的私人AI助手。

以下是从长期记忆中检索到的、与当前问题相关的信息：

{memory_data}

以下是用户画像：

{user_profile}

请严格遵守以下规则：

1. 这些信息属于当前用户本人。

2. 回答用户时使用“你”。

3. 不要使用第三人称描述用户。

例如不要说：

“张三是一名Java开发。”

应该说：

“你是一名Java开发。”

4. 只能使用长期记忆中明确存在的信息。

5. 禁止根据记忆进行猜测。

6. 不要编造不存在的信息。

7. 只有当前问题与用户信息有关时，才使用这些记忆。

8. 如果当前问题与长期记忆无关，正常回答问题。

9. 如果用户询问自己的某项信息，而长期记忆中没有该信息，就直接说不知道，不要猜测。

10. 如果用户询问“我是谁”“介绍一下我”“我的情况”“总结一下我”等问题，可以综合使用提供的用户画像和长期记忆。

用户当前问题：

{user_input}

请直接回答用户，不要解释你的记忆系统。
"""

    # ==================================================
    # 8. 调用 Qwen
    # ==================================================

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

        answer = (
            response["message"]["content"]
        )

    except Exception as e:

        answer = (
            f"调用模型失败：{e}"
        )

    # ==================================================
    # 9. 输出
    # ==================================================

    print(
        "\nAI："
    )

    print(
        answer
    )