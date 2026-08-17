class MemoryVector:


    def __init__(self):

        # ==========================================
        # 概念 -> 技术扩展
        #
        # 用于解决：
        #
        # 数据库 ≈ MySQL
        # 缓存 ≈ Redis
        #
        # 注意：
        # 这里只做查询扩展
        # 不修改用户记忆
        # ==========================================


        self.concept_map = {


            # =========================
            # 数据库
            # =========================

            "数据库":[

                "MySQL",

                "PostgreSQL",

                "MongoDB",

                "Redis"

            ],


            "数据库经验":[

                "MySQL",

                "PostgreSQL",

                "MongoDB",

                "Redis"

            ],



            "关系型数据库":[

                "MySQL",

                "PostgreSQL"

            ],



            "nosql":[

                "MongoDB",

                "Redis"

            ],



            "非关系型数据库":[

                "MongoDB",

                "Redis"

            ],



            # =========================
            # 后端
            # =========================

            "后端":[

                "Java",

                "Spring Boot",

                "MySQL",

                "Redis"

            ],



            "java后端":[

                "Java",

                "Spring Boot",

                "Spring MVC",

                "MyBatis",

                "MySQL",

                "Redis"

            ],



            # =========================
            # 缓存
            # =========================

            "缓存":[

                "Redis"

            ],



            "消息队列":[

                "RabbitMQ",

                "Kafka"

            ],



            # =========================
            # 容器
            # =========================

            "容器":[

                "Docker",

                "Kubernetes"

            ],



            "云原生":[

                "Docker",

                "Kubernetes"

            ],



            # =========================
            # Python生态
            # =========================

            "python后端":[

                "Python",

                "Flask",

                "Django"

            ],



            "web开发":[

                "Spring Boot",

                "Flask",

                "Django",

                "Vue.js"

            ]

        }



    # ======================================
    # 查询扩展
    #
    # 输入：
    #
    # 我有没有数据库经验
    #
    #
    # 输出：
    #
    # [
    #   MySQL,
    #   MongoDB,
    #   Redis
    # ]
    #
    # ======================================


    def expand_query(
            self,
            text
    ):


        result = []


        text_lower = (
            text.lower()
        )


        for concept, values in self.concept_map.items():


            if concept.lower() in text_lower:


                result.extend(
                    values
                )


        # 去重

        result = list(
            set(result)
        )


        return result