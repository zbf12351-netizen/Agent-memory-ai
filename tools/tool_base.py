class Tool:

    def __init__(
        self,
        name,
        description,
        func
    ):

        self.name = name

        self.description = description

        self.func = func


    # ==================================================
    # 执行工具
    # ==================================================

    def run(
        self,
        *args,
        **kwargs
    ):

        return self.func(
            *args,
            **kwargs
        )