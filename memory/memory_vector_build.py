import json


from memory.memory_embedding import MemoryEmbedding
from memory.memory_vector_store import MemoryVectorStore



class MemoryVectorBuilder:


    def __init__(self):

        self.user_file = (
            "memory/users/001.json"
        )

        self.embedding = MemoryEmbedding()

        self.vector_store = MemoryVectorStore()



    def build(self):


        # ==========================
        # 读取长期记忆
        # ==========================

        with open(
            self.user_file,
            "r",
            encoding="utf-8"
        ) as f:

            memory = json.load(f)



        print("当前记忆:")

        print(memory)



        # ==========================
        # 清空旧vector
        # ==========================

        self.vector_store.save([])



        # ==========================
        # 构建字段向量
        # ==========================

        for key,value in memory.items():


            # 提取真正内容

            if isinstance(value, dict):

                content = value.get(
                    "value",
                    value
                )

            else:

                content = value



            text = (
                key
                +
                ":"
                +
                str(content)
            )


            print(
                "\n生成向量:"
            )

            print(text)



            embedding = (
                self.embedding.embed(
                    [text]
                )[0]
            )



            self.vector_store.add(

                key,

                content,

                embedding

            )



        print(
            "\nVector构建完成"
        )


        print(
            self.vector_store.load()
        )




if __name__ == "__main__":


    builder = MemoryVectorBuilder()

    builder.build()