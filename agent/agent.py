import ollama
import json
import re

from memory.memory_long import LongTermMemory
from memory.memory_judge import MemoryJudge
from memory.memory_extract import MemoryExtractor
from memory.memory_update import MemoryUpdate
from memory.memory_retrieval import MemoryRetrieval
from memory.memory_formatter import MemoryFormatter
from memory.memory_filter import MemoryFilter
from memory.memory_answer import MemoryAnswer

from tools.tool_base import Tool
from tools.tool_manager import ToolManager
from tools.calculator import calculator


class Agent:

    def __init__(self):

        # ==================================================
        # 1. 长期记忆
        # ==================================================

        self.long_memory = LongTermMemory(
            user_id="001"
        )

        print("DEBUG 1: LongTermMemory完成")

        # ==================================================
        # 2. 记忆模块
        # ==================================================

        self.judge = MemoryJudge()

        print("DEBUG 2: MemoryJudge完成")

        self.extractor = MemoryExtractor()

        print("DEBUG 3: MemoryExtractor完成")

        self.update = MemoryUpdate()

        print("DEBUG 4: MemoryUpdate完成")

        self.memory_filter = MemoryFilter()

        print("DEBUG 5: MemoryFilter完成")

        self.retrieval = MemoryRetrieval()

        print("DEBUG 6: MemoryRetrieval完成")

        self.formatter = MemoryFormatter()

        print("DEBUG 7: MemoryFormatter完成")

        self.memory_answer = MemoryAnswer()

        print("DEBUG 8: MemoryAnswer完成")

        # ==================================================
        # 3. LLM
        # ==================================================

        self.model = "qwen2.5:7b"

        # ==================================================
        # 4. 工具系统
        # ==================================================

        self.tool_manager = ToolManager()

        calculator_tool = Tool(
            name="calculator",
            description="计算两个数字的加减乘除",
            func=calculator
        )

        self.tool_manager.register(
            calculator_tool
        )

    # ==================================================
    # 工具描述
    # ==================================================

    def get_tool_descriptions(self):

        tools = self.tool_manager.get_all()

        result = []

        for name, tool in tools.items():

            result.append(
                {
                    "name": tool.name,
                    "description": tool.description
                }
            )

        return result

    # ==================================================
    # 获取记忆字段
    # ==================================================

    def get_memory_keys(self):

        try:

            memory = self.long_memory.get_memory()

            if not isinstance(memory, dict):

                return []

            return list(memory.keys())

        except Exception:

            return []

    # ==================================================
    # V4.2
    # 判断是否为否定式个人陈述
    #
    # 例如：
    #
    # 我不会Go
    # 我不会C++
    # 我不会Java
    # 我不喜欢足球
    # 我讨厌篮球
    #
    # 这些都不能进入memory
    # ==================================================

    def is_negative_personal_statement(
        self,
        user_input
    ):

        text = user_input.strip().lower()

        # ==================================================
        # 如果是问题，不判断为否定式陈述
        #
        # 例如：
        #
        # 我不会C++吗
        # 我不喜欢足球吗
        #
        # 这些属于查询
        # ==================================================

        question_markers = [
            "吗",
            "么",
            "呢",
            "?",
            "？"
        ]

        for marker in question_markers:

            if marker in text:

                return False

        # ==================================================
        # 否定个人事实
        # ==================================================

        negative_patterns = [

            # ------------------------------------------------
            # 喜好
            # ------------------------------------------------

            "我不喜欢",
            "我不爱",
            "我讨厌",
            "我不太喜欢",
            "我不喜欢吃",
            "我不喜欢喝",

            # ------------------------------------------------
            # 技能 / 学习
            # ------------------------------------------------

            "我不会",
            "我不熟悉",
            "我不擅长",
            "我没有学过",
            "我没学过",
            "我没有掌握",

            # ------------------------------------------------
            # 工作 / 身份
            # ------------------------------------------------

            "我不是",

            # ------------------------------------------------
            # 居住
            # ------------------------------------------------

            "我不住",
            "我没有住在",

            # ------------------------------------------------
            # 目标 / 计划
            # ------------------------------------------------

            "我不打算",
            "我不准备",
            "我不希望",
            "我的目标不是",

            # ------------------------------------------------
            # 一般否定
            # ------------------------------------------------

            "我没有",
            "我没",
            "我从不",
            "我从来不"
        ]

        for pattern in negative_patterns:

            if pattern in text:

                return True

        return False

    # ==================================================
    # V4.2
    # 判断是不是个人事实查询
    # ==================================================

    def is_personal_fact_query(
        self,
        user_input
    ):

        text = user_input.strip().lower()

        question_patterns = [

            "我喜欢",
            "我爱",
            "我讨厌",

            "我叫什么",
            "我是谁",
            "我多大",
            "我的年龄",
            "我的岁数",

            "我的工作",
            "我的职业",
            "我的职位",

            "我住哪里",
            "我住哪",
            "我的城市",
            "我的居住地",

            "我的技能",
            "我会什么",
            "我会哪些",
            "我掌握什么",

            "我的爱好",
            "我的兴趣",
            "我平时喜欢什么",

            "我的目标",
            "我的计划",
            "我的规划"
        ]

        for pattern in question_patterns:

            if pattern in text:

                if (
                    "吗" in text
                    or "么" in text
                    or "呢" in text
                    or "？" in text
                    or "?" in text
                    or pattern in [
                        "我叫什么",
                        "我是谁",
                        "我多大",
                        "我的年龄",
                        "我的岁数",
                        "我的工作",
                        "我的职业",
                        "我的职位",
                        "我住哪里",
                        "我住哪",
                        "我的城市",
                        "我的居住地",
                        "我的技能",
                        "我会什么",
                        "我会哪些",
                        "我的爱好",
                        "我的兴趣",
                        "我平时喜欢什么",
                        "我的目标",
                        "我的计划",
                        "我的规划"
                    ]
                ):

                    return True

        return False

    # ==================================================
    # 快速记忆检测
    # ==================================================

    def fast_memory_check(
        self,
        user_input
    ):

        text = user_input.strip().lower()

        # ==================================================
        # 否定事实保护
        #
        # 注意：
        # route() 中还会进行一次最高优先级保护。
        #
        # 这里保留是为了双重保护。
        # ==================================================

        if self.is_negative_personal_statement(
            user_input
        ):

            return False

        # ==================================================
        # 精准个人信息查询
        # ==================================================

        if self.retrieval.detect_exact_keys(
            text
        ):

            return True

        # ==================================================
        # 综合型个人信息查询
        # ==================================================

        if self.retrieval.expand_intent(
            text
        ):

            return True

        # ==================================================
        # 主动保存型个人信息
        # ==================================================

        save_patterns = [

            # 姓名
            "我叫",
            "我的名字是",
            "我的姓名是",
            "我姓名是",

            # 年龄
            "我今年",
            "我的年龄是",
            "我的岁数是",
            "我的年纪是",

            # 城市
            "我住",
            "我住在",
            "我生活在",
            "我居住在",

            # 工作
            "我是一名",
            "我的工作是",
            "我的职业是",
            "我的职位是",
            "我从事",

            # 技能
            "我会",
            "我掌握",
            "我熟悉",
            "我擅长",
            "我的技术是",
            "我的技术栈是",
            "我的技能是",

            # 爱好
            "我喜欢",
            "我爱好",
            "我的爱好是",
            "我的兴趣是",
            "我平时喜欢",

            # 目标
            "我的目标是",
            "我的计划是",
            "我打算",
            "我准备",
            "我希望",
            "我的规划是"
        ]

        for pattern in save_patterns:

            if pattern in text:

                if self.is_negative_personal_statement(
                    user_input
                ):

                    return False

                return True

        return False

    # ==================================================
    # 快速工具检测
    #
    # 修复：
    #
    # C++            -> 不误判
    # C/C++          -> 不误判
    # Spring-Boot     -> 不误判
    #
    # 20+30           -> tool
    # 10*2            -> tool
    # 100/4           -> tool
    # 20-5            -> tool
    #
    # 我的年龄+20     -> memory_tool
    # ==================================================

    def fast_tool_check(
        self,
        user_input
    ):

        text = user_input.strip()

        lower_text = text.lower()

        # ==================================================
        # 1. 技术名称保护
        # ==================================================

        technical_terms = [

            "c++",
            "cpp",
            "c/c++",
            "spring-boot",
            "spring boot",
            "node.js",
            "vue.js"
        ]

        for term in technical_terms:

            if term in lower_text:

                personal_skill_words = [

                    "我会",
                    "我不会",
                    "我熟悉",
                    "我不熟悉",
                    "我掌握",
                    "我没有掌握",
                    "我学过",
                    "我没学过",
                    "我没有学过",
                    "我擅长",
                    "我不擅长",
                    "我的技能",
                    "我的技术",
                    "技术栈",
                    "技能",
                    "学习",
                    "了解"
                ]

                for word in personal_skill_words:

                    if word in lower_text:

                        return False

                # 如果是问技术是什么
                if (
                    "是什么" in lower_text
                    or "什么是" in lower_text
                    or "怎么学" in lower_text
                    or "如何学" in lower_text
                ):

                    return False

        # ==================================================
        # 2. 中文数学关键词
        # ==================================================

        math_words = [

            "加",
            "减",
            "乘",
            "除",
            "翻倍"
        ]

        for word in math_words:

            if word in text:

                return True

        # ==================================================
        # 3. 真正的数字表达式
        # ==================================================

        math_patterns = [

            r"\d+\s*\+\s*\d+",
            r"\d+\s*-\s*\d+",
            r"\d+\s*\*\s*\d+",
            r"\d+\s*/\s*\d+",

            r"\d+\.\d+\s*\+\s*\d+",
            r"\d+\.\d+\s*-\s*\d+",
            r"\d+\.\d+\s*\*\s*\d+",
            r"\d+\.\d+\s*/\s*\d+"
        ]

        for pattern in math_patterns:

            if re.search(
                pattern,
                text
            ):

                return True

        return False

    # ==================================================
    # 第一层 Router
    #
    # V4.2重要修复：
    #
    # 否定式个人陈述必须拥有最高优先级。
    #
    # 不再让它进入LLM Router。
    # ==================================================

    def route(
        self,
        user_input
    ):

        # ==================================================
        # 第一优先级：否定式个人陈述
        # ==================================================

        if self.is_negative_personal_statement(
            user_input
        ):

            print(
                "\n快速Router：normal"
            )

            print(
                "原因：检测到否定式个人陈述"
            )

            return {
                "route": "normal"
            }

        # ==================================================
        # 第二优先级：快速记忆检测
        # ==================================================

        memory_match = self.fast_memory_check(
            user_input
        )

        # ==================================================
        # 第三优先级：快速工具检测
        # ==================================================

        tool_match = self.fast_tool_check(
            user_input
        )

        # ==================================================
        # memory + tool
        # ==================================================

        if memory_match and tool_match:

            print(
                "\n快速Router：memory_tool"
            )

            return {
                "route": "memory_tool"
            }

        # ==================================================
        # memory
        # ==================================================

        if memory_match:

            print(
                "\n快速Router：memory"
            )

            return {
                "route": "memory"
            }

        # ==================================================
        # tool
        # ==================================================

        if tool_match:

            print(
                "\n快速Router：tool"
            )

            return {
                "route": "tool"
            }

        # ==================================================
        # 最后才交给LLM
        # ==================================================

        return self.llm_route(
            user_input
        )

    # ==================================================
    # LLM Router
    # ==================================================

    def llm_route(
        self,
        user_input
    ):

        tools = self.get_tool_descriptions()

        prompt = f"""
你是AI Agent路由器。

判断用户问题属于：

normal
memory
tool
memory_tool

用户问题：

{user_input}

规则：

1. 如果用户询问自己的姓名、年龄、工作、技能、爱好、城市、目标，
返回memory。

2. 如果用户主动告诉你自己的正向个人事实，
返回memory。

例如：

我叫张三
我今年21岁
我是Python开发
我住济南
我喜欢篮球
我会Python
我的目标是找到8k工作

返回memory。

3. 否定式个人陈述必须返回normal。

例如：

我不喜欢足球
我不喜欢篮球
我讨厌足球
我不会Java
我不会C++
我不会Go
我没有学过Redis

这些返回normal。

4. 如果用户询问自己的个人事实，
即使这个事实可能不存在于记忆中，
也返回memory。

例如：

我喜欢足球吗
我喜欢乒乓球吗
我会Java吗
我会C++吗

这些都返回memory。

5. 如果用户自己的信息参与计算，
返回memory_tool。

例如：

我的年龄加20是多少
我的岁数乘2是多少
我的年龄减5是多少
我的年龄+20是多少

返回memory_tool。

6. 如果普通数学计算，
返回tool。

例如：

20+30是多少
10*2是多少
100/4是多少

返回tool。

7. 其他问题返回normal。

只返回JSON：

{{
    "route": "normal"
}}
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

            content = response[
                "message"
            ][
                "content"
            ].strip()

            print(
                "\nLLM路由判断："
            )

            print(content)

            if "{" in content:

                content = content[
                    content.index("{"):
                ]

            if "}" in content:

                content = content[
                    :content.rindex("}") + 1
                ]

            result = json.loads(
                content
            )

            route = result.get(
                "route",
                "normal"
            )

            if route not in [
                "normal",
                "memory",
                "tool",
                "memory_tool"
            ]:

                route = "normal"

            return {
                "route": route
            }

        except Exception as e:

            print(
                "\nRouter异常：",
                e
            )

            return {
                "route": "normal"
            }

    # ==================================================
    # 处理长期记忆
    # ==================================================

    def process_memory(
        self,
        user_input
    ):

        negative_statement = (
            self.is_negative_personal_statement(
                user_input
            )
        )

        judge_result = self.judge.judge(
            user_input
        )

        # ==================================================
        # 双重保护
        # ==================================================

        if negative_statement:

            judge_result["need_save"] = False

        print(
            "\n记忆判断："
        )

        print(
            judge_result
        )

        # ==================================================
        # 保存记忆
        # ==================================================

        if judge_result.get(
            "need_save"
        ):

            new_memory = (
                self.extractor.extract(
                    user_input
                )
            )

            new_memory = (
                self.memory_filter.filter(
                    new_memory
                )
            )

            print(
                "\n提取到的记忆："
            )

            print(
                new_memory
            )

            old_memory = (
                self.long_memory.get_memory()
            )

            if new_memory:

                update_result = (
                    self.update.update(
                        old_memory,
                        new_memory
                    )
                )

                print(
                    "\n记忆更新方式："
                )

                print(
                    update_result
                )

                for key, value in new_memory.items():

                    action = update_result.get(
                        key
                    )

                    if not action:

                        continue

                    print(
                        f"\n正在保存记忆："
                        f"{key} = {value}"
                    )

                    self.long_memory.save_memory(
                        key,
                        value,
                        action
                    )

        # ==================================================
        # 获取全部长期记忆
        # ==================================================

        all_memory = (
            self.long_memory.get_memory()
        )

        print(
            "\n全部长期记忆："
        )

        print(
            self.formatter.format(
                all_memory
            )
        )

        # ==================================================
        # 本次需要使用的记忆
        # ==================================================

        memory_data = {}

        if judge_result.get(
            "need_memory"
        ):

            memory_data = (
                self.retrieval.retrieve(
                    user_input,
                    all_memory
                )
            )

            memory_data = (
                self.formatter.format(
                    memory_data
                )
            )

        print(
            "\n本次使用记忆："
        )

        print(
            memory_data
        )

        return (
            judge_result,
            memory_data,
            all_memory
        )

    # ==================================================
    # 工具判断
    # ==================================================

    def decide_tool(
        self,
        user_input,
        memory_data
    ):

        tools = self.get_tool_descriptions()

        tools_json = json.dumps(
            tools,
            ensure_ascii=False,
            indent=2
        )

        memory_json = json.dumps(
            memory_data,
            ensure_ascii=False,
            indent=2
        )

        prompt = f"""
你是工具调用决策器。

用户问题：

{user_input}

用户信息：

{memory_json}

可用工具：

{tools_json}

calculator支持：

add
subtract
multiply
divide

如果需要数学计算：

返回：

{{
    "need_tool": true,
    "tool_name": "calculator",
    "arguments": {{
        "a": 1,
        "b": 2,
        "operation": "add"
    }}
}}

如果不需要：

{{
    "need_tool": false
}}

规则：

1. a必须是数字。
2. b必须是数字。
3. operation只能是：
add
subtract
multiply
divide

只返回JSON。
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

            content = response[
                "message"
            ][
                "content"
            ].strip()

            print(
                "\nLLM工具判断："
            )

            print(content)

            if "{" in content:

                content = content[
                    content.index("{"):
                ]

            if "}" in content:

                content = content[
                    :content.rindex("}") + 1
                ]

            result = json.loads(
                content
            )

            if not result.get(
                "need_tool"
            ):

                return {
                    "need_tool": False
                }

            tool_name = result.get(
                "tool_name"
            )

            arguments = result.get(
                "arguments",
                {}
            )

            tool = self.tool_manager.get(
                tool_name
            )

            if not tool:

                return {
                    "need_tool": False
                }

            if tool_name == "calculator":

                if not isinstance(
                    arguments,
                    dict
                ):

                    return {
                        "need_tool": False
                    }

                a = arguments.get("a")

                b = arguments.get("b")

                operation = arguments.get(
                    "operation"
                )

                if isinstance(
                    a,
                    bool
                ) or not isinstance(
                    a,
                    (int, float)
                ):

                    return {
                        "need_tool": False
                    }

                if isinstance(
                    b,
                    bool
                ) or not isinstance(
                    b,
                    (int, float)
                ):

                    return {
                        "need_tool": False
                    }

                if operation not in [
                    "add",
                    "subtract",
                    "multiply",
                    "divide"
                ]:

                    return {
                        "need_tool": False
                    }

            return result

        except Exception as e:

            print(
                "\n工具判断失败：",
                e
            )

            return {
                "need_tool": False
            }

    # ==================================================
    # 执行工具
    # ==================================================

    def execute_tool(
        self,
        tool_name,
        arguments
    ):

        print(
            "\n准备执行工具："
        )

        print(
            tool_name
        )

        print(
            "\n工具参数："
        )

        print(
            arguments
        )

        try:

            result = self.tool_manager.run(
                tool_name,
                **arguments
            )

            print(
                "\n工具执行结果："
            )

            print(
                result
            )

            return result

        except Exception as e:

            print(
                "\n工具执行异常："
            )

            print(e)

            return {
                "success": False,
                "error": str(e)
            }

    # ==================================================
    # 工具回答
    # ==================================================

    def generate_tool_answer(
        self,
        user_input,
        tool_result,
        memory_data
    ):

        result_json = json.dumps(
            tool_result,
            ensure_ascii=False
        )

        memory_json = json.dumps(
            memory_data,
            ensure_ascii=False
        )

        prompt = f"""
用户问题：

{user_input}

用户信息：

{memory_json}

计算结果：

{result_json}

直接回答用户。

规则：

1. 不要提及工具。
2. 不要提及Agent。
3. 不要提及Router。
4. 不要编造。
5. 简洁自然。
6. 只输出最终答案。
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

        except Exception:

            if isinstance(
                tool_result,
                dict
            ):

                return str(
                    tool_result.get(
                        "result",
                        tool_result
                    )
                )

            return str(
                tool_result
            )

    # ==================================================
    # 普通回答
    # ==================================================

    def generate_normal_answer(
        self,
        user_input,
        memory_data
    ):

        memory_json = json.dumps(
            memory_data,
            ensure_ascii=False
        )

        prompt = f"""
你是用户的私人AI助手。

用户问题：

{user_input}

用户信息：

{memory_json}

请正常回答。

规则：

1. 不要编造。
2. 如果使用用户信息，只能使用提供的信息。
3. 不要提及Agent。
4. 不要提及Router。
5. 不要提及长期记忆。
6. 简洁自然。
7. 只输出最终回答。
"""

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

    # ==================================================
    # 检查查询是否真的命中目标记忆
    # ==================================================

    def has_target_memory(
        self,
        user_input,
        memory_data
    ):

        if not memory_data:

            return False

        text = user_input.strip().lower()

        # ==================================================
        # 爱好
        # ==================================================

        if (
            "喜欢" in text
            or "爱好" in text
            or "兴趣" in text
            or "爱" in text
        ):

            hobby = memory_data.get(
                "hobby"
            )

            if not hobby:

                return False

            if isinstance(
                hobby,
                list
            ):

                for item in hobby:

                    if str(item).lower() in text:

                        return True

                return False

            return str(
                hobby
            ).lower() in text

        # ==================================================
        # 姓名
        # ==================================================

        if (
            "叫什么" in text
            or "名字" in text
            or "姓名" in text
        ):

            return bool(
                memory_data.get("name")
            )

        # ==================================================
        # 年龄
        # ==================================================

        if (
            "多大" in text
            or "年龄" in text
            or "岁数" in text
        ):

            return "age" in memory_data

        # ==================================================
        # 工作
        # ==================================================

        if (
            "工作" in text
            or "职业" in text
            or "职位" in text
        ):

            return "job" in memory_data

        # ==================================================
        # 城市
        # ==================================================

        if (
            "住哪里" in text
            or "住哪" in text
            or "城市" in text
            or "居住" in text
        ):

            return "city" in memory_data

        # ==================================================
        # 技能
        # ==================================================

        if (
            "技能" in text
            or "会什么" in text
            or "会哪些" in text
            or "掌握" in text
        ):

            return "skill" in memory_data

        # ==================================================
        # 目标
        # ==================================================

        if (
            "目标" in text
            or "计划" in text
            or "规划" in text
        ):

            return "goal" in memory_data

        return bool(memory_data)

    # ==================================================
    # 主流程
    # ==================================================

    def run(
        self,
        user_input
    ):

        route_result = self.route(
            user_input
        )

        route = route_result.get(
            "route",
            "normal"
        )

        print(
            "\nAgent路由："
        )

        print(
            route
        )

        # ==================================================
        # normal
        # ==================================================

        if route == "normal":

            return self.generate_normal_answer(
                user_input,
                {}
            )

        # ==================================================
        # memory
        # ==================================================

        if route == "memory":

            (
                judge_result,
                memory_data,
                all_memory
            ) = self.process_memory(
                user_input
            )

            # ==================================================
            # 保存型输入
            # ==================================================

            if (
                judge_result.get("need_save")
                and not judge_result.get("need_memory")
            ):

                extracted = (
                    self.extractor.extract(
                        user_input
                    )
                )

                extracted = (
                    self.memory_filter.filter(
                        extracted
                    )
                )

                new_memory = {}

                for key in extracted:

                    if key in all_memory:

                        new_memory[key] = all_memory[key]

                if new_memory:

                    return self.memory_answer.answer(
                        user_input,
                        self.formatter.format(
                            new_memory
                        )
                    )

            # ==================================================
            # 查询型输入
            # ==================================================

            if judge_result.get(
                "need_memory"
            ):

                if self.is_personal_fact_query(
                    user_input
                ):

                    if not self.has_target_memory(
                        user_input,
                        memory_data
                    ):

                        return self.generate_unknown_memory_answer(
                            user_input
                        )

            return self.memory_answer.answer(
                user_input,
                memory_data
            )

        # ==================================================
        # tool
        # ==================================================

        if route == "tool":

            tool_decision = self.decide_tool(
                user_input,
                {}
            )

            print(
                "\n工具判断结果："
            )

            print(
                tool_decision
            )

            if not tool_decision.get(
                "need_tool"
            ):

                return self.generate_normal_answer(
                    user_input,
                    {}
                )

            tool_result = self.execute_tool(
                tool_decision.get(
                    "tool_name"
                ),
                tool_decision.get(
                    "arguments",
                    {}
                )
            )

            return self.generate_tool_answer(
                user_input,
                tool_result,
                {}
            )

        # ==================================================
        # memory_tool
        # ==================================================

        if route == "memory_tool":

            (
                judge_result,
                memory_data,
                all_memory
            ) = self.process_memory(
                user_input
            )

            if not memory_data:

                memory_data = (
                    self.retrieval.retrieve(
                        user_input,
                        all_memory
                    )
                )

                memory_data = (
                    self.formatter.format(
                        memory_data
                    )
                )

            tool_decision = self.decide_tool(
                user_input,
                memory_data
            )

            print(
                "\n工具判断结果："
            )

            print(
                tool_decision
            )

            if not tool_decision.get(
                "need_tool"
            ):

                return self.generate_normal_answer(
                    user_input,
                    memory_data
                )

            tool_result = self.execute_tool(
                tool_decision.get(
                    "tool_name"
                ),
                tool_decision.get(
                    "arguments",
                    {}
                )
            )

            return self.generate_tool_answer(
                user_input,
                tool_result,
                memory_data
            )

        return self.generate_normal_answer(
            user_input,
            {}
        )

    # ==================================================
    # 不存在的个人记忆统一回答
    # ==================================================

    def generate_unknown_memory_answer(
        self,
        user_input
    ):

        prompt = f"""
用户问题：

{user_input}

这个问题是在询问用户自己的个人信息。

但是当前长期记忆中没有足够信息证明这个事实成立。

请直接告诉用户：

目前没有记录或没有足够信息确认。

特别注意：

1. 不要根据其他爱好推断。
2. 不要根据相似信息推断。
3. 不要把“喜欢篮球”推断成“喜欢足球”。
4. 不要把“喜欢羽毛球”推断成“不喜欢足球”。
5. 不要编造。
6. 简洁自然。
7. 不要提及Agent。
8. 不要提及Router。
9. 不要提及长期记忆。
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

        except Exception:

            return "目前没有足够信息确认。"


# ==========================================================
# 启动
# ==========================================================

if __name__ == "__main__":

    agent = Agent()

    print()

    print("=" * 60)

    print("          Agent V4.2")

    print("=" * 60)

    print()

    print("已加载：")

    print("- 长期记忆")
    print("- 快速记忆检索")
    print("- calculator")
    print("- 四路由")
    print("- 否定事实保护")
    print("- 个人事实查询保护")
    print("- C++等技术名称保护")

    print()

    print("输入 exit 退出")

    while True:

        user_input = input(
            "\n你："
        )

        if user_input.strip().lower() == "exit":

            print(
                "Agent退出"
            )

            break

        try:

            answer = agent.run(
                user_input
            )

            print(
                "\nAI："
            )

            print(
                answer
            )

        except KeyboardInterrupt:

            print(
                "\n\n检测到 Ctrl+C，本次输入已取消。"
            )

            continue

        except Exception as e:

            print(
                "\nAgent运行异常："
            )

            print(e)

            print(
                "\nAgent没有退出，可以继续输入。"
            )