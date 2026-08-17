import os


class UserManager:


    def __init__(self):

        # 用户记忆目录

        self.user_dir = os.path.join(
            "memory",
            "users"
        )


        if not os.path.exists(
            self.user_dir
        ):

            os.makedirs(
                self.user_dir
            )



    # =====================
    # 获取用户文件
    # =====================

    def get_user_file(
            self,
            user_id
    ):


        file_path = os.path.join(
            self.user_dir,
            f"{user_id}.json"
        )


        return file_path



    # =====================
    # 创建用户
    # =====================

    def create_user(
            self,
            user_id
    ):


        file_path = self.get_user_file(
            user_id
        )


        if not os.path.exists(
            file_path
        ):


            with open(
                file_path,
                "w",
                encoding="utf-8"
            ) as f:


                f.write("{}")



        return file_path