from memory.memory_retrieval import MemoryRetrieval


memory = {

    "job":{
        "value":"Python开发",
        "importance":9
    },


    "hobby":{
        "value":[
            "篮球",
            "羽毛球"
        ],
        "importance":4
    }

}


retrieval = MemoryRetrieval()


result = retrieval.retrieve(
    "今天天气怎么样",
    memory
)

print(
retrieval.retrieve(
    "我的职业是什么",
    memory
)
)


print(
retrieval.retrieve(
    "我的兴趣是什么",
    memory
)
)


print(
retrieval.retrieve(
    "介绍一下我",
    memory
)
)


print(
retrieval.retrieve(
    "今天天气怎么样",
    memory
)
)
print(result)