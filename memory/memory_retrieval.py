import math
import re
import json
import os

class MemoryRetrieval:

    def __init__(self):

        # ==============================
        # 向量库路径
        # ==============================

        self.vector_path = (
            "memory/vector_store/vector.json"
        )
        # ==================================================
        # 用户画像字段
        # ==================================================

        self.profile_keys = [
            "name",
            "age",
            "job",
            "skill",
            "hobby",
            "city",
            "goal"
        ]

        # ==================================================
        # 技术名称标准化
        # ==================================================

        self.skill_normalize_map = {

            "java": "Java",

            "python": "Python",

            "go": "Go",
            "golang": "Go",

            "c++": "C++",
            "cpp": "C++",

            "c语言": "C",

            "javascript": "JavaScript",
            "js": "JavaScript",

            "typescript": "TypeScript",
            "ts": "TypeScript",

            "spring": "Spring",

            "springboot": "Spring Boot",
            "spring boot": "Spring Boot",
            "spring-boot": "Spring Boot",

            "springmvc": "Spring MVC",
            "spring mvc": "Spring MVC",
            "spring-mvc": "Spring MVC",

            "redis": "Redis",

            "mysql": "MySQL",

            "postgresql": "PostgreSQL",
            "postgres": "PostgreSQL",

            "mongodb": "MongoDB",
            "mongo": "MongoDB",

            "docker": "Docker",

            "kubernetes": "Kubernetes",
            "k8s": "Kubernetes",

            "git": "Git",

            "linux": "Linux",

            "vue": "Vue.js",
            "vuejs": "Vue.js",
            "vue.js": "Vue.js",

            "react": "React",
            "reactjs": "React",

            "node": "Node.js",
            "nodejs": "Node.js",
            "node.js": "Node.js",

            "flask": "Flask",

            "django": "Django",

            "mybatis": "MyBatis",

            "hibernate": "Hibernate",

            "maven": "Maven",

            "gradle": "Gradle"
        }

        # ==================================================
        # 技术生态关系
        #
        # 注意：
        #
        # 这里是“单向关系”
        #
        # Spring Boot -> Java
        #
        # 但：
        #
        # Java -> Spring Boot
        #
        # 不成立
        # ==================================================

        self.skill_parent_map = {

            "Spring": "Java",

            "Spring Boot": "Java",

            "Spring MVC": "Java",

            "MyBatis": "Java",

            "Hibernate": "Java",

            "Maven": "Java",

            "Gradle": "Java",

            "Flask": "Python",

            "Django": "Python",

            "Vue.js": "JavaScript",

            "React": "JavaScript",

            "Node.js": "JavaScript"
        }

        # ==================================================
        # 技术生态关系
        #
        # 用于显示和判断
        # ==================================================

        self.skill_relation_map = {

            "Java": [
                "Java",
                "Spring",
                "Spring Boot",
                "Spring MVC",
                "MyBatis",
                "Hibernate",
                "Maven",
                "Gradle"
            ],

            "Python": [
                "Python",
                "Flask",
                "Django"
            ],

            "JavaScript": [
                "JavaScript",
                "Vue.js",
                "React",
                "Node.js"
            ],

            "TypeScript": [
                "TypeScript"
            ],

            "Go": [
                "Go"
            ],

            "C++": [
                "C++"
            ],

            "C": [
                "C"
            ]
        }

        # ==================================================
        # 精准字段查询关键词
        # ==================================================

        self.exact_map = {

            "name": [
                "我是谁",
                "我叫什么",
                "我的名字",
                "我的姓名",
                "叫什么名字",
                "姓名是什么",
                "名字是什么",
                "你知道我是谁吗",
                "你知道我的名字吗",
                "别人应该怎么称呼我",
                "别人怎么称呼我",
                "别人一般怎么叫我",
                "我的称呼",
                "怎么叫我",
                "如何称呼我"
            ],

            "age": [
                "我多大",
                "我几岁",
                "我多少岁",
                "我的年龄",
                "我的岁数",
                "我的年纪",
                "年龄是多少",
                "岁数是多少",
                "今年多大",
                "今年几岁",
                "今年多少岁",
                "我今年多大",
                "我今年几岁",
                "你知道我多大吗",
                "你知道我几岁吗",
                "你知道我今年几岁吗",
                "你记得我的年龄吗"
            ],

            "job": [

                "我的工作",
                "我的职业",
                "我的职位",
                "我的行业",

                "我做什么工作",
                "我是什么职业",
                "我是做什么的",

                "我的工作是什么",
                "我的职业是什么",

                "你知道我是干什么的吗",
                "你知道我是干嘛的吗",

                "我做什么工作的",

                "我靠什么养活自己",
                "我靠什么吃饭",
                "我靠什么工作",

                "我从事什么工作",
                "我是干什么的",

                # 新增
                "我之前做什么开发",
                "之前做什么开发",
                "以前做什么开发",
                "以前从事什么开发",
                "之前是什么开发",
                "以前是什么开发",
                "我做过什么开发",
                "我以前做什么工作",
                "我之前是什么工作",
                "以前是什么工作"

            ],

            "skill": [
                "我的技能",
                "我的技术",
                "我的技术栈",
                "我会什么",
                "我会哪些技术",
                "我擅长什么",
                "我的能力",
                "我掌握什么技术",
                "我熟悉什么技术",
                "你记得我会什么技术吗",
                "你知道我会什么技术吗",
                "我会哪些东西",
                "我会什么东西"
            ],

            "hobby": [
                "我的爱好",
                "我的兴趣",
                "我的兴趣爱好",
                "我喜欢什么",
                "我平时喜欢什么",
                "我有什么爱好",
                "我平时喜欢干什么",
                "我平时喜欢做什么"
            ],

            "city": [
                "我在哪里",
                "我住哪里",
                "我住在哪里",
                "我的城市",
                "我在哪个城市",
                "我居住在哪里",
                "我的居住地",
                "我住哪",
                "我现在住哪",
                "我现在住在哪里",
                "你知道我住哪里吗"
            ],

            "goal": [
                "我的目标",
                "我的计划",
                "我的未来计划",
                "我的职业目标",
                "我打算做什么",
                "我未来想做什么",
                "我的规划",
                "我有什么目标"
            ]
        }

        # ==================================================
        # 综合画像查询
        # ==================================================

        self.summary_words = [
            "介绍一下我",
            "介绍我自己",
            "介绍一下自己",
            "总结一下我",
            "总结我的情况",
            "关于我",
            "我的信息",
            "我的情况",
            "个人信息",
            "个人情况",
            "我的个人介绍",
            "帮我介绍自己",
            "你了解我多少",
            "说说我的情况",
            "说说你了解的我",
            "你还记得我什么",
            "你还记得我的哪些信息",
            "你记得我吗",
            "你还记得我吗",
            "说说你知道的关于我的信息"
        ]

    # ==================================================
    # 技术名称标准化
    # ==================================================

    def normalize_skill(
        self,
        skill
    ):

        if not skill:
            return skill

        text = str(skill).strip()

        text = text.strip(
            " \t\r\n，。！？、；：,.!?;:"
        )

        key = text.lower()

        if key in self.skill_normalize_map:

            return self.skill_normalize_map[key]

        return text

    # ==================================================
    # 标准化用户查询技术
    # ==================================================

    def normalize_skill_query(
        self,
        skill
    ):

        return self.normalize_skill(skill)

    # ==================================================
    # 控制台显示专用
    # ==================================================

    def clean_for_display(
        self,
        data
    ):

        if isinstance(data, dict):

            result = {}

            for key, value in data.items():

                if key == "embedding":

                    continue

                result[key] = self.clean_for_display(
                    value
                )

            return result

        if isinstance(data, list):

            return [
                self.clean_for_display(item)
                for item in data
            ]

        return data

    # ==================================================
    # 返回真正 memory value
    # ==================================================

    def get_memory_value(
        self,
        value
    ):

        if isinstance(value, dict):

            return value.get(
                "value",
                value
            )

        return value

    # ==================================================
    # 获取直接保存的技能
    # ==================================================

    def get_memory_skills(
        self,
        memory
    ):

        if "skill" not in memory:

            return []

        raw_value = memory["skill"]

        value = self.get_memory_value(
            raw_value
        )

        if isinstance(value, list):

            return [
                self.normalize_skill(item)
                for item in value
            ]

        if value:

            return [
                self.normalize_skill(value)
            ]

        return []

    # ==================================================
    # 判断：
    #
    # 用户是否明确拥有某个技能
    #
    # 只允许直接匹配
    # ==================================================

    def has_direct_skill(
        self,
        memory,
        target
    ):

        target = self.normalize_skill(
            target
        )

        target_lower = str(
            target
        ).lower()

        skills = self.get_memory_skills(
            memory
        )

        for skill in skills:

            if str(skill).lower() == target_lower:

                return True

        return False

    # ==================================================
    # 判断：
    #
    # 用户是否可以通过技术生态关系
    # 推断拥有某个“上层技术”
    #
    # 例如：
    #
    # Spring Boot -> Java
    #
    # Flask -> Python
    #
    # Vue -> JavaScript
    #
    # 注意：
    #
    # Java -> Spring Boot
    #
    # 不允许
    # ==================================================

    def has_inferred_skill(
        self,
        memory,
        target
    ):

        target = self.normalize_skill(
            target
        )

        skills = self.get_memory_skills(
            memory
        )

        for skill in skills:

            parent = self.skill_parent_map.get(
                skill
            )

            if not parent:

                continue

            if parent == target:

                return True, skill

        return False, None

    # ==================================================
    # 技能查询
    #
    # 返回：
    #
    # direct
    # inferred
    # unknown
    # ==================================================

    def check_skill_relation(
        self,
        memory,
        target
    ):

        target = self.normalize_skill(
            target
        )

        # ------------------------------------------
        # 第一层：直接事实
        # ------------------------------------------

        if self.has_direct_skill(
            memory,
            target
        ):

            return {
                "status": "direct",
                "target": target,
                "source": target
            }

        # ------------------------------------------
        # 第二层：生态推理
        # ------------------------------------------

        inferred, source = (
            self.has_inferred_skill(
                memory,
                target
            )
        )

        if inferred:

            return {
                "status": "inferred",
                "target": target,
                "source": source
            }

        # ------------------------------------------
        # 第三层：未知
        # ------------------------------------------

        return {
            "status": "unknown",
            "target": target,
            "source": None
        }

    # ==================================================
    # 识别具体事实询问
    # ==================================================

    def detect_specific_fact_query(
        self,
        user_input
    ):

        text = user_input.strip()

        # ==================================================
        # 爱好查询
        # ==================================================

        hobby_patterns = [

            r"^我喜欢(.+?)(吗|么)[？?]?$",

            r"^我爱好(.+?)(吗|么)[？?]?$",

            r"^我有没有喜欢(.+?)[？?]?$",

            r"^我有喜欢(.+?)(吗|么)[？?]?$"
        ]

        for pattern in hobby_patterns:

            match = re.match(
                pattern,
                text
            )

            if match:

                value = match.group(
                    1
                ).strip()

                if value:

                    return (
                        "hobby",
                        value
                    )

        # ==================================================
        # 技能查询
        # ==================================================

        skill_patterns = [

            r"^我会(.+?)(吗|么)[？?]?$",

            r"^我懂(.+?)(吗|么)[？?]?$",

            r"^我熟悉(.+?)(吗|么)[？?]?$",

            r"^我掌握(.+?)(吗|么)[？?]?$",

            r"^我擅长(.+?)(吗|么)[？?]?$",

            r"^我会不会(.+?)[？?]?$",

            r"^我是否会(.+?)[？?]?$",

            r"^我有没有学过(.+?)[？?]?$",

            r"^我学过(.+?)(吗|么)[？?]?$",

            r"^我有没有掌握(.+?)[？?]?$",

            r"^我有没有学会(.+?)[？?]?$"
        ]

        for pattern in skill_patterns:

            match = re.match(
                pattern,
                text
            )

            if match:

                value = match.group(
                    1
                ).strip()

                if value:

                    value = (
                        self.normalize_skill_query(
                            value
                        )
                    )

                    return (
                        "skill",
                        value
                    )

        return None

    # ==================================================
    # 精准字段识别
    # ==================================================

    def detect_exact_keys(
        self,
        user_input
    ):

        text = user_input.strip().lower()

        result = []

        for key, words in self.exact_map.items():

            for word in words:

                if word.lower() in text:

                    result.append(key)

                    break

        return result

    # ==================================================
    # 综合画像识别
    # ==================================================

    def expand_intent(
        self,
        user_input
    ):

        text = user_input.strip().lower()

        for word in self.summary_words:

            if word.lower() in text:

                return self.profile_keys.copy()

        return []

    # ==================================================
    # 快速查询
    # ==================================================

    def is_fast_memory_query(
        self,
        user_input
    ):

        if self.detect_specific_fact_query(
            user_input
        ):

            return True

        if self.detect_exact_keys(
            user_input
        ):

            return True

        if self.expand_intent(
            user_input
        ):

            return True

        return False

    # ==================================================
    # 余弦相似度
    # ==================================================

    def cosine_similarity(
        self,
        vector1,
        vector2
    ):

        if not vector1 or not vector2:

            return 0

        if len(vector1) != len(vector2):

            return 0

        try:

            dot_product = sum(
                a * b
                for a, b in zip(
                    vector1,
                    vector2
                )
            )

            norm1 = math.sqrt(
                sum(
                    a * a
                    for a in vector1
                )
            )

            norm2 = math.sqrt(
                sum(
                    b * b
                    for b in vector2
                )
            )

            if norm1 == 0 or norm2 == 0:

                return 0

            return (
                dot_product /
                (norm1 * norm2)
            )

        except Exception:

            return 0

    # ==================================================
    # 判断 skill 是否存在
    #
    # 兼容旧接口
    #
    # 注意：
    # 现在这里的 value_exists
    # 只负责“直接事实”
    #
    # 技术生态推理由：
    #
    # check_skill_relation
    #
    # 负责
    # ==================================================

    def value_exists(
        self,
        memory_value,
        target
    ):

        target_standard = self.normalize_skill(
            target
        )

        target_lower = str(
            target_standard
        ).strip().lower()

        if isinstance(
            memory_value,
            list
        ):

            skills = memory_value

        else:

            skills = [
                memory_value
            ]

        for item in skills:

            item_standard = self.normalize_skill(
                item
            )

            item_lower = str(
                item_standard
            ).strip().lower()

            if item_lower == target_lower:

                return True

        return False

    # ==================================================
    # 精确查询具体事实
    # ==================================================

    def retrieve_specific_fact(
        self,
        user_input,
        memory
    ):

        detected = (
            self.detect_specific_fact_query(
                user_input
            )
        )

        if not detected:

            return None

        key, target = detected

        # ==================================================
        # Hobby
        # ==================================================

        if key == "hobby":

            if key not in memory:

                return {

                    "_fact_query": True,

                    "_fact_exists": False,

                    "_fact_key": key,

                    "_fact_value": target,

                    "_fact_status": "unknown",

                    "_fact_source": None
                }

            raw_value = memory[key]

            memory_value = (
                self.get_memory_value(
                    raw_value
                )
            )

            exists = self.value_exists(
                memory_value,
                target
            )

            return {

                "_fact_query": True,

                "_fact_exists": exists,

                "_fact_key": key,

                "_fact_value": target,

                "_fact_status": (
                    "direct"
                    if exists
                    else "unknown"
                ),

                "_fact_source": (
                    target
                    if exists
                    else None
                ),

                **(
                    {
                        key: memory_value
                    }
                    if exists
                    else {}
                )
            }

        # ==================================================
        # Skill
        # ==================================================

        if key == "skill":

            relation = (
                self.check_skill_relation(
                    memory,
                    target
                )
            )

            status = relation["status"]

            result = {

                "_fact_query": True,

                "_fact_exists": (
                    status != "unknown"
                ),

                "_fact_key": key,

                "_fact_value": target,

                "_fact_status": status,

                "_fact_source": relation.get(
                    "source"
                )
            }

            # ------------------------------------------
            # 直接技能
            # ------------------------------------------

            if status == "direct":

                result["skill"] = (
                    self.get_memory_skills(
                        memory
                    )
                )

            # ------------------------------------------
            # 推理技能
            # ------------------------------------------

            elif status == "inferred":

                result["skill"] = {
                    "target": target,
                    "source": relation["source"]
                }

            return result

        return None

    # ==================================================
    # 精准字段查询
    # ==================================================

    def retrieve_exact(
        self,
        user_input,
        memory
    ):

        if not memory:

            return {}

        # ==================================================
        # 第一优先级：
        # 具体事实
        # ==================================================

        specific = (
            self.retrieve_specific_fact(
                user_input,
                memory
            )
        )

        if specific is not None:

            print(
                "\n具体事实匹配："
            )

            print(
                self.clean_for_display(
                    specific
                )
            )

            return specific

        # ==================================================
        # 第二优先级：
        # 精准字段
        # ==================================================

        exact_keys = (
            self.detect_exact_keys(
                user_input
            )
        )

        if exact_keys:

            result = {}

            for key in exact_keys:

                if key in memory:

                    result[key] = (
                        self.get_memory_value(
                            memory[key]
                        )
                    )

            print(
                "\n精准记忆匹配："
            )

            print(
                exact_keys
            )

            print(
                self.clean_for_display(
                    result
                )
            )

            return result

        # ==================================================
        # 第三优先级：
        # 综合画像
        # ==================================================

        intent_keys = (
            self.expand_intent(
                user_input
            )
        )

        if intent_keys:

            result = {}

            for key in intent_keys:

                if key in memory:

                    result[key] = (
                        self.get_memory_value(
                            memory[key]
                        )
                    )

            print(
                "\n综合记忆匹配："
            )

            print(
                intent_keys
            )

            print(
                self.clean_for_display(
                    result
                )
            )

            return result

        return None

    # ==================================================
    # 主检索
    # ==================================================

    def retrieve(
        self,
        user_input,
        memory,
        top_k=5
    ):

        if not memory:

            return {}

        # ==================================================
        # 第一层：
        # 精确匹配
        # ==================================================

        exact_result = (
            self.retrieve_exact(
                user_input,
                memory
            )
        )

        if exact_result is not None:

            return exact_result

        # ==================================================
        # 第二层：
        # Embedding
        # ==================================================

        print(
            "\n进入语义检索："
        )

        try:

            from memory.memory_embedding import (
                MemoryEmbedding
            )

            embedding = MemoryEmbedding()

            query_embedding = embedding.embed(
                [user_input]
            )

            if not query_embedding:

                return {}

            query_embedding = (
                query_embedding[0]
            )

        except Exception as e:

            print(
                "Embedding失败：",
                e
            )

            return {}

        scores = []


        # ==================================================
        # 加载独立vector.json
        # ==================================================

        try:

            with open(
                self.vector_path,
                "r",
                encoding="utf-8"
            ) as f:

                vector_data = json.load(f)


        except Exception as e:

            print(
                "读取vector失败:",
                e
            )

            return {}



        # ==================================================
        # 计算向量相似度
        # ==================================================

        for item in vector_data:


            key = item.get(
                "key"
            )


            memory_embedding = item.get(
                "embedding",
                []
            )


            if not memory_embedding:

                continue



            similarity = (
                self.cosine_similarity(
                    query_embedding,
                    memory_embedding
                )
            )


            if similarity <= 0:

                continue



            score = similarity * 100

            # ==============================
            # 个人信息字段权重
            # ==============================

            field_weight = {

                "job": 30,

                "skill": 25,

                "goal": 20,

                "name": 15,

                "age": 10,

                "city": 5,

                "hobby": 5

            }


            score += field_weight.get(
                key,
                0
            )


            # ==============================
            # 用户问题增强
            # ==============================

            if key == "job":

                if (
                    "开发" in user_input
                    or
                    "工作" in user_input
                    or
                    "职业" in user_input
                ):

                    score += 50


            if key == "skill":

                if (
                    "技术" in user_input
                    or
                    "技能" in user_input
                ):

                    score += 40


            scores.append(
                (
                    key,
                    item.get("value"),
                    score
                )
            )



        # ==================================================
        # 排序
        # ==================================================

        scores.sort(
            key=lambda x:x[2],
            reverse=True
        )



        print(
            "\n向量相关性评分:"
        )


        for key,value,score in scores:

            print(
                f"{key}: {round(score,2)}"
            )



        # ==================================================
        # 返回结果
        # ==================================================

        result = {}


        for key,value,score in scores[:top_k]:

            result[key] = value



        print(
            "\n向量检索结果:"
        )


        print(result)



        return result