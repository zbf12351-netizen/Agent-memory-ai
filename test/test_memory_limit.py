from memory.memory_limit import MemoryLimit
import json


limit = MemoryLimit()



# =========================
# 测试1：hobby数量限制
# =========================

memory = {

    "hobby": {

        "value":[
            "篮球",
            "羽毛球",
            "游泳",
            "跑步",
            "网球",
            "乒乓球",
            "摄影",
            "唱歌",
            "旅游",
            "电影",
            "音乐",
            "游戏"
        ],

        "importance":4

    }

}



print("\n==========测试1 hobby限制==========")

result = limit.check(memory)


print(
    json.dumps(
        result,
        ensure_ascii=False,
        indent=4
    )
)



print(
    "hobby数量:",
    len(
        result["hobby"]["value"]
    )
)





# =========================
# 测试2：history限制
# =========================


memory={


"job":{


"value":"Python开发",


"importance":9,


"history":[

    {
        "value":"Java开发",
        "time":"1"
    },

    {
        "value":"PHP开发",
        "time":"2"
    },

    {
        "value":"Go开发",
        "time":"3"
    },

    {
        "value":"C++开发",
        "time":"4"
    },

    {
        "value":"前端开发",
        "time":"5"
    },

    {
        "value":"AI开发",
        "time":"6"
    },

    {
        "value":"大模型开发",
        "time":"7"
    }

]

}

}



print("\n==========测试2 history限制==========")

result = limit.check(memory)



print(
    json.dumps(
        result,
        ensure_ascii=False,
        indent=4
    )
)



print(
    "history数量:",
    len(
        result["job"]["history"]
    )
)







# =========================
# 测试3：总数量限制
# =========================


memory={}



# 创建25条记忆

for i in range(25):

    memory[
        "test"+str(i)
    ]={

        "value":"data",

        "importance":i%10

    }



# 添加核心记忆

memory["name"]={

    "value":"王一",

    "importance":10

}


memory["job"]={

    "value":"Python开发",

    "importance":9

}



print("\n==========测试3 总数量限制==========")



result=limit.check(memory)



print(
    json.dumps(
        result,
        ensure_ascii=False,
        indent=4
    )
)



print(
    "最终数量:",
    len(result)
)



print(
    "name是否存在:",
    "name" in result
)


print(
    "job是否存在:",
    "job" in result
)