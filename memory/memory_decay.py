from datetime import datetime


class MemoryDecay:


    def __init__(self):


        # 永久保护

        self.protected_keys=[

            "name",
            "job",
            "goal"

        ]



    # =====================
    # 当前时间
    # =====================

    def get_time(self):

        return datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S.%f"
        )




    # =====================
    # 计算天数
    # =====================

    def calculate_days(
            self,
            last_access
    ):


        if not last_access:

            return 0



        try:

            last_time=datetime.strptime(
                last_access,
                "%Y-%m-%d %H:%M:%S.%f"
            )


            days=(
                datetime.now()
                -
                last_time
            ).days


            return days


        except:

            return 0





    # =====================
    # 单条衰减
    # =====================

    def decay_item(
            self,
            item
    ):


        importance=item.get(
            "importance",
            5
        )


        confidence=item.get(
            "confidence",
            0.8
        )


        access_count=item.get(
            "access_count",
            0
        )



        days=self.calculate_days(
            item.get(
                "last_access_time"
            )
        )



        # 超过30天

        if days > 30:

            importance -= 1

            confidence -= 0.05




        # 超过180天

        if days >180:

            importance -=2

            confidence -=0.1





        # 高频使用增强

        if access_count>=10:

            importance +=1

            confidence +=0.05





        # 限制

        importance=max(
            1,
            min(
                importance,
                10
            )
        )


        confidence=max(
            0.1,
            min(
                confidence,
                1
            )
        )



        item["importance"]=importance


        item["confidence"]=round(
            confidence,
            2
        )


        # 记录衰减时间

        item["last_decay_time"]=self.get_time()



        return item






    # =====================
    # 总入口
    # =====================

    def apply(
            self,
            memory
    ):



        delete_keys=[]



        for key,value in list(memory.items()):



            # 永久记忆

            if key in self.protected_keys:

                continue



            if not isinstance(
                    value,
                    dict
            ):

                continue




            value=self.decay_item(
                value
            )



            memory[key]=value





            # 删除低价值记忆


            if (
                    value.get(
                        "importance",
                        1
                    )
                    <=1

                    and

                    value.get(
                        "access_count",
                        0
                    )
                    ==0
            ):


                delete_keys.append(
                    key
                )





        for key in delete_keys:

            del memory[key]



        return memory