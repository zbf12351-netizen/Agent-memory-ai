import json
import os
from datetime import datetime

from memory.memory_limit import MemoryLimit
from memory.memory_decay import MemoryDecay
from memory.memory_user import UserManager
from memory.memory_embedding import MemoryEmbedding


class LongTermMemory:

    def __init__(self, user_id="001"):

        # =========================
        # 用户
        # =========================

        user_manager = UserManager()

        self.file_path = user_manager.create_user(
            user_id
        )

        self.user_id = user_id

        # =========================
        # 记忆限制
        # =========================

        self.limit = MemoryLimit()

        # =========================
        # 记忆衰减
        # =========================

        self.decay = MemoryDecay()

        # =========================
        # Embedding
        # =========================

        self.embedding = MemoryEmbedding()

        print("当前用户：")
        print(user_id)

        print("记忆文件位置：")
        print(
            os.path.abspath(
                self.file_path
            )
        )

    # ==================================================
    # 时间
    # ==================================================

    def get_time(self):

        return datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S.%f"
        )

    # ==================================================
    # 重要程度
    # ==================================================

    def get_importance(self, key):

        importance_map = {

            "name": 10,

            "job": 9,

            "skill": 8,

            "goal": 8,

            "city": 6,

            "hobby": 4,

            "age": 7

        }

        return importance_map.get(
            key,
            5
        )

    # ==================================================
    # Embedding
    # ==================================================

    def create_embedding(self, value):

        try:

            if isinstance(value, list):

                text = "、".join(
                    str(item)
                    for item in value
                )

            else:

                text = str(value)

            if not text.strip():

                return []

            print(
                "\n正在生成 embedding..."
            )

            print(
                "Embedding文本：",
                text
            )

            result = self.embedding.embed(
                [text]
            )

            if not result:

                print(
                    "Embedding生成失败"
                )

                return []

            vector = result[0]

            print(
                "Embedding生成成功，维度：",
                len(vector)
            )

            return vector

        except Exception as e:

            print(
                "Embedding生成异常：",
                e
            )

            return []

    # ==================================================
    # 保存记忆
    # ==================================================

    def save_memory(
            self,
            key,
            value,
            action,
            source="user_input"
    ):

        key = key.strip().lower()

        memory = self.get_memory(
            apply_decay=False
        )

        now = self.get_time()

        importance = self.get_importance(
            key
        )

        # ==================================================
        # REPLACE
        # ==================================================

        if action == "replace":

            # --------------------------
            # 新记忆
            # --------------------------

            if key not in memory:

                memory[key] = {

                    "value": value,

                    "embedding":
                        self.create_embedding(
                            value
                        ),

                    "created_time": now,

                    "updated_time": now,

                    "source": source,

                    "importance": importance,

                    "confidence": 0.9,

                    "access_count": 0,

                    "last_access_time": now

                }

            # --------------------------
            # 修改旧记忆
            # --------------------------

            else:

                item = memory[key]

                old_value = item.get(
                    "value"
                )

                # 值发生变化
                if old_value != value:

                    history = item.get(
                        "history",
                        []
                    )

                    # 防止重复记录
                    if (
                        not history
                        or
                        history[-1].get("value")
                        != old_value
                    ):

                        history.append(
                            {
                                "value": old_value,
                                "time": now
                            }
                        )

                    item["history"] = (
                        history[
                            -self.limit.max_history:
                        ]
                    )

                    item["value"] = value

                    # 重新生成 embedding
                    item["embedding"] = (
                        self.create_embedding(
                            value
                        )
                    )

                item["updated_time"] = now

                item["importance"] = importance

                item["confidence"] = 0.9

                item["last_access_time"] = now

                item["source"] = source

        # ==================================================
        # MERGE
        # ==================================================

        elif action == "merge":

            # --------------------------
            # 新建列表记忆
            # --------------------------

            if key not in memory:

                memory[key] = {

                    "value": [],

                    "embedding": [],

                    "created_time": now,

                    "updated_time": now,

                    "source": source,

                    "importance": importance,

                    "confidence": 0.9,

                    "access_count": 0,

                    "last_access_time": now

                }

            item = memory[key]

            if not isinstance(
                    item.get("value"),
                    list
            ):

                item["value"] = []

            # --------------------------
            # 添加新值
            # --------------------------

            if isinstance(value, list):

                for new_value in value:

                    if (
                        new_value
                        not in item["value"]
                    ):

                        item["value"].append(
                            new_value
                        )

            else:

                if value not in item["value"]:

                    item["value"].append(
                        value
                    )

            # --------------------------
            # 限制列表数量
            # --------------------------

            max_size = (
                self.limit.max_list_size.get(
                    key
                )
            )

            if max_size:

                item["value"] = (
                    item["value"][
                        -max_size:
                    ]
                )

            # --------------------------
            # 更新时间
            # --------------------------

            item["updated_time"] = now

            item["last_access_time"] = now

            item["source"] = source

            # --------------------------
            # 重新生成 embedding
            # --------------------------

            item["embedding"] = (
                self.create_embedding(
                    item["value"]
                )
            )

        else:

            print(
                "未知记忆更新方式：",
                action
            )

            return

        # ==================================================
        # 限制
        # ==================================================

        memory = self.limit.check(
            memory
        )

        # ==================================================
        # 保存
        # ==================================================

        self.save(
            memory
        )

    # ==================================================
    # 获取记忆
    # ==================================================

    def get_memory(
            self,
            apply_decay=True
    ):

        try:

            with open(
                    self.file_path,
                    "r",
                    encoding="utf-8"
            ) as f:

                memory = json.load(f)

        except Exception as e:

            print(
                "读取记忆文件失败：",
                e
            )

            memory = {}

        if not isinstance(
                memory,
                dict
        ):

            memory = {}

        changed = False

        now = self.get_time()

        # ==================================================
        # 数据格式检查
        # ==================================================

        for key, value in list(
                memory.items()
        ):

            new_key = (
                str(key)
                .strip()
                .lower()
            )

            if new_key != key:

                memory[new_key] = value

                del memory[key]

                key = new_key

                changed = True

            # ==================================================
            # 新格式
            # ==================================================

            if (
                    isinstance(value, dict)
                    and
                    "value" in value
            ):

                # confidence
                if "confidence" not in value:

                    value["confidence"] = 0.8

                    changed = True

                # access_count
                if "access_count" not in value:

                    value["access_count"] = 0

                    changed = True

                # last_access_time
                if "last_access_time" not in value:

                    value["last_access_time"] = (
                        value.get(
                            "updated_time",
                            now
                        )
                    )

                    changed = True

                # history
                if "history" not in value:

                    value["history"] = []

                    changed = True

                # importance
                if "importance" not in value:

                    value["importance"] = (
                        self.get_importance(
                            key
                        )
                    )

                    changed = True

                # ==================================================
                # Embedding
                # ==================================================

                if (
                        "embedding" not in value
                        or
                        not value["embedding"]
                ):

                    print(
                        "\n发现没有 embedding 的记忆：",
                        key
                    )

                    value["embedding"] = (
                        self.create_embedding(
                            value["value"]
                        )
                    )

                    changed = True

                continue

            # ==================================================
            # 老格式迁移
            # ==================================================

            memory[key] = {

                "value": value,

                "embedding":
                    self.create_embedding(
                        value
                    ),

                "created_time": now,

                "updated_time": now,

                "source": "migration",

                "importance":
                    self.get_importance(
                        key
                    ),

                "confidence": 0.8,

                "access_count": 0,

                "last_access_time": now,

                "history": []

            }

            changed = True

        # ==================================================
        # 衰减
        # ==================================================

        if apply_decay:

            before = json.dumps(
                memory,
                ensure_ascii=False,
                sort_keys=True
            )

            memory = self.decay.apply(
                memory
            )

            after = json.dumps(
                memory,
                ensure_ascii=False,
                sort_keys=True
            )

            if before != after:

                changed = True

        # ==================================================
        # 保存修正后的数据
        # ==================================================

        if changed:

            self.save(
                memory
            )

        return memory

    # ==================================================
    # 保存文件
    # ==================================================

    def save(self, memory):

        try:

            with open(
                    self.file_path,
                    "w",
                    encoding="utf-8"
            ) as f:

                json.dump(
                    memory,
                    f,
                    ensure_ascii=False,
                    indent=4
                )

        except Exception as e:

            print(
                "保存长期记忆失败：",
                e
            )

    # ==================================================
    # 增加访问次数
    # ==================================================

    def increase_access(self, keys):

        memory = self.get_memory(
            apply_decay=False
        )

        now = self.get_time()

        for key in keys:

            if key not in memory:

                continue

            item = memory[key]

            if not isinstance(
                    item,
                    dict
            ):

                continue

            item["access_count"] = (
                item.get(
                    "access_count",
                    0
                )
                + 1
            )

            item["last_access_time"] = now

        self.save(
            memory
        )

    # ==================================================
    # 更新时间
    # ==================================================

    def touch_memory(self, keys):

        memory = self.get_memory(
            apply_decay=False
        )

        now = self.get_time()

        for key in keys:

            if key in memory:

                if isinstance(
                        memory[key],
                        dict
                ):

                    memory[key][
                        "last_access_time"
                    ] = now

        self.save(
            memory
        )