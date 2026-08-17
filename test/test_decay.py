from memory.memory_decay import MemoryDecay


memory = {


"hobby":{

    "value":[
        "篮球",
        "羽毛球"
    ],

    "importance":4,

    "confidence":0.8,

    "access_count":0,

    # 模拟一年没有访问
    "last_access_time":
    "2025-01-01 00:00:00.000000"

}

}



decay = MemoryDecay()


result = decay.apply(
    memory
)


print(result)