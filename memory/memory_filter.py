class MemoryFilter:

    # 允许长期记忆字段
    ALLOWED_KEYS = {
        "name",
        "age",
        "job",
        "city",
        "hobby",
        "skill",
        "goal"
    }


    def filter(self, memories):

        result = {}

        if not isinstance(
            memories,
            dict
        ):
            return result


        for key, value in memories.items():

            # ==================================================
            # 只允许规定字段
            # ==================================================

            if key not in self.ALLOWED_KEYS:
                continue


            # ==================================================
            # None
            # ==================================================

            if value is None:
                continue


            # ==================================================
            # 空字符串
            # ==================================================

            if isinstance(value, str):

                value = value.strip()

                if value == "":
                    continue


            # ==================================================
            # 空列表
            # ==================================================

            if isinstance(value, list):

                if len(value) == 0:
                    continue


            result[key] = value


        return result