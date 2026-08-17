import json
import os


class MemoryVectorStore:


    def __init__(self):

        self.file_path = (
            "memory/vector_store/vector.json"
        )


        folder = os.path.dirname(
            self.file_path
        )


        if not os.path.exists(folder):

            os.makedirs(folder)


        if not os.path.exists(
            self.file_path
        ):

            with open(
                self.file_path,
                "w",
                encoding="utf-8"
            ) as f:

                json.dump(
                    [],
                    f,
                    ensure_ascii=False,
                    indent=4
                )



    def add(
        self,
        key,
        value,
        embedding
    ):

        data = self.load()


        item = {

            "key": key,

            "value": value,

            "embedding": embedding

        }


        data.append(item)


        self.save(data)



    def load(self):

        try:

            with open(
                self.file_path,
                "r",
                encoding="utf-8"
            ) as f:

                return json.load(f)

        except:

            return []



    def save(
        self,
        data
    ):

        with open(
            self.file_path,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                data,
                f,
                ensure_ascii=False,
                indent=4
            )