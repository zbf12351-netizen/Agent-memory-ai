class MemoryUpdate:

    def update(
        self,
        old_memory,
        new_memory
    ):

        merge_keys = [
            "hobby",
            "skill"
        ]

        result = {}

        for key, value in new_memory.items():

            if key in merge_keys:

                result[key] = "merge"

            else:

                result[key] = "replace"

        return result