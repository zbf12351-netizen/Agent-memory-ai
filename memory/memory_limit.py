class MemoryLimit:


    def __init__(self):


        # 列表最大数量

        self.max_list_size={

            "hobby":10,

            "skill":10

        }



        # history最大数量

        self.max_history=5



        # 总记忆数量

        self.max_memory_size=20




        # 永久保护

        self.protected_keys=[

            "name",

            "job",

            "goal"

        ]





    # =====================
    # 列表限制
    # =====================

    def limit_list(
            self,
            key,
            memory
    ):


        if key in self.max_list_size:


            if (
                key in memory

                and

                isinstance(
                    memory[key],
                    dict
                )

                and

                isinstance(
                    memory[key].get(
                        "value"
                    ),
                    list
                )
            ):


                values=memory[key]["value"]



                if len(values)>self.max_list_size[key]:


                    memory[key]["value"]=(
                        values[
                            -self.max_list_size[key]:
                        ]
                    )


        return memory





    # =====================
    # history限制
    # =====================

    def limit_history(
            self,
            key,
            memory
    ):


        if key in memory:


            if (
                isinstance(
                    memory[key],
                    dict
                )

                and

                "history" in memory[key]
            ):


                history=memory[key]["history"]



                memory[key]["history"]=(
                    history[
                        -self.max_history:
                    ]
                )


        return memory





    # =====================
    # 总数量限制
    # =====================

    def limit_total(
            self,
            memory
    ):



        if len(memory)<=self.max_memory_size:

            return memory





        candidates=[]



        for key,value in memory.items():



            # 永久保护

            if key in self.protected_keys:

                continue



            # 防止旧格式

            if not isinstance(
                    value,
                    dict
            ):

                continue




            importance=value.get(
                "importance",
                1
            )


            confidence=value.get(
                "confidence",
                0.5
            )


            access=value.get(
                "access_count",
                0
            )



            # 删除评分

            # 越低越容易删除

            score=(

                importance

                +

                confidence*5

                +

                access*0.5

            )



            candidates.append(
                (
                    key,
                    score
                )
            )





        # 小的优先删除

        candidates.sort(
            key=lambda x:x[1]
        )




        while len(memory)>self.max_memory_size:



            if not candidates:

                break



            remove_key=candidates.pop(0)[0]



            del memory[remove_key]



        return memory





    # =====================
    # 总入口
    # =====================

    def check(
            self,
            memory
    ):



        for key in list(memory.keys()):


            memory=self.limit_list(
                key,
                memory
            )



        for key in list(memory.keys()):


            memory=self.limit_history(
                key,
                memory
            )



        memory=self.limit_total(
            memory
        )



        return memory