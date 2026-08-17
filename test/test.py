from memory.memory_extract import MemoryExtractor


extractor = MemoryExtractor()


tests = [
    {
        "input":"我叫张三，今年26岁，在济南工作，是Java后端开发，喜欢篮球和羽毛球",
        "expect":{
            "name":"张三",
            "age":26,
            "city":"济南",
            "job":"Java后端开发",
            "hobby":["篮球","羽毛球"]
        }
    },

    {
        "input":"我准备学习Spring Boot和Redis，希望今年找到8k以上的工作",
        "expect":{
            "skill":["Spring Boot","Redis"],
            "goal":"找到8k以上工作"
        }
    },

    {
        "input":"我现在住山东济南",
        "expect":{
            "city":"济南"
        }
    }
]


for test in tests:

    print("="*50)

    print("输入：", test["input"])

    result = extractor.extract(test["input"])

    print("期望：", test["expect"])

    print("实际：", result)