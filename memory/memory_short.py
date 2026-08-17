from datetime import datetime


class ShortTermMemory:

    def __init__(
            self,
            max_messages=10
    ):

        # ==================================================
        # 最大保存消息数量
        #
        # 10条消息 = 最近5轮用户+AI对话
        # ==================================================

        self.max_messages = max_messages

        # ==================================================
        # 短期记忆
        #
        # 保存格式：
        #
        # {
        #     "role": "user",
        #     "content": "我最近在学Redis",
        #     "time": "..."
        # }
        #
        # role：
        # user / assistant
        # ==================================================

        self.messages = []


    # ==================================================
    # 添加消息
    # ==================================================

    def add_message(
            self,
            role,
            content
    ):

        if not content:

            return

        message = {

            "role": role,

            "content": str(content),

            "time": datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

        }

        self.messages.append(
            message
        )

        # ==================================================
        # 超过最大数量
        #
        # 删除最旧消息
        # ==================================================

        if len(self.messages) > self.max_messages:

            self.messages = (

                self.messages[
                    -self.max_messages:
                ]

            )


    # ==================================================
    # 获取最近消息
    # ==================================================

    def get_recent(
            self,
            count=None
    ):

        if not self.messages:

            return []

        if count is None:

            count = self.max_messages

        return (

            self.messages[
                -count:
            ]

        )


    # ==================================================
    # 获取最近一轮
    #
    # 一轮：
    #
    # user
    # assistant
    # ==================================================

    def get_last_turn(self):

        if not self.messages:

            return []

        result = []

        # 从后往前找
        for message in reversed(
            self.messages
        ):

            result.insert(
                0,
                message
            )

            # 找到user之后
            # 如果前面已经有assistant
            # 就认为找到一轮

            if (
                message["role"]
                == "user"
                and
                len(result) >= 2
            ):

                break

        return result


    # ==================================================
    # 搜索短期记忆
    #
    # 简单关键词搜索
    #
    # 第一版不使用embedding
    #
    # 因为短期记忆本身就很短
    # ==================================================

    def search(
            self,
            query,
            top_k=5
    ):

        if not query:

            return []

        query = str(
            query
        ).lower()

        results = []

        # ==================================================
        # 计算简单匹配程度
        # ==================================================

        for message in self.messages:

            content = str(
                message.get(
                    "content",
                    ""
                )
            ).lower()

            score = 0

            # ==================================================
            # 完整query匹配
            # ==================================================

            if query in content:

                score += 10

            # ==================================================
            # 中文按字符匹配
            # 英文按单词匹配
            # ==================================================

            query_words = []

            # 中文字符
            for char in query:

                if not char.isspace():

                    query_words.append(
                        char
                    )

            # ==================================================
            # 统计匹配
            # ==================================================

            for word in query_words:

                if word in content:

                    score += 1

            if score > 0:

                results.append(

                    (
                        message,
                        score
                    )

                )

        # ==================================================
        # 排序
        # ==================================================

        results.sort(

            key=lambda x: x[1],

            reverse=True

        )

        # ==================================================
        # 返回消息
        # ==================================================

        return [

            item[0]

            for item in results[
                :top_k
            ]

        ]


    # ==================================================
    # 获取上下文文本
    #
    # 给LLM使用
    # ==================================================

    def get_context(
            self,
            count=6
    ):

        recent = self.get_recent(
            count
        )

        if not recent:

            return ""

        context = []

        for message in recent:

            role = message.get(
                "role",
                ""
            )

            content = message.get(
                "content",
                ""
            )

            if role == "user":

                context.append(
                    f"用户：{content}"
                )

            elif role == "assistant":

                context.append(
                    f"AI：{content}"
                )

        return "\n".join(
            context
        )


    # ==================================================
    # 判断是否为空
    # ==================================================

    def is_empty(self):

        return len(
            self.messages
        ) == 0


    # ==================================================
    # 获取数量
    # ==================================================

    def size(self):

        return len(
            self.messages
        )


    # ==================================================
    # 清空短期记忆
    # ==================================================

    def clear(self):

        self.messages = []


    # ==================================================
    # 获取全部短期记忆
    # ==================================================

    def get_all(self):

        return self.messages