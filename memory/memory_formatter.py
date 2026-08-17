class MemoryFormatter:

    def format(self, memory):

        result = {}

        if not memory:
            return result

        for key, value in memory.items():

            # ==========================================
            # 新格式
            # ==========================================

            if (
                isinstance(value, dict)
                and
                "value" in value
            ):

                result[key] = value["value"]

            # ==========================================
            # 旧格式
            # ==========================================

            else:

                result[key] = value

        return result