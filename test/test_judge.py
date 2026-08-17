from memory.memory_judge import MemoryJudge


judge=MemoryJudge()


tests=[
    "你好",
    "谢谢",
    "我是张三",
    "我今年26岁",
    "我喜欢篮球",
    "我学习Redis",
    "我今天吃火锅",
    "我以后想成为AI工程师"
]


for text in tests:

    print("="*30)

    print(text)

    print(
        judge.judge(text)
    )