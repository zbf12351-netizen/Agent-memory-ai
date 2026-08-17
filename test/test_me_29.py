from memory.memory_long import LongTermMemory
from memory.memory_retrieval import MemoryRetrieval
from memory.memory_formatter import MemoryFormatter
from memory.memory_update import MemoryUpdate


# 初始化
memory = LongTermMemory()
retrieval = MemoryRetrieval()
formatter = MemoryFormatter()
update = MemoryUpdate()


print("\n========== 1. 检查读取长期记忆 ==========")

all_memory = memory.get_memory()

print(all_memory)


print("\n========== 2. 检查字段完整性 ==========")

for key, value in all_memory.items():

    print("\n字段:", key)

    print("value:",
          value.get("value"))

    print("importance:",
          value.get("importance"))

    print("confidence:",
          value.get("confidence"))

    print("access_count:",
          value.get("access_count"))



print("\n========== 3. 测试 Retrieval ==========")


test_questions = [

    "我的职业是什么",

    "我的兴趣是什么",

    "我的职业和兴趣是什么",

    "今天天气怎么样"

]


for q in test_questions:


    result = retrieval.retrieve(
        q,
        all_memory
    )


    print("\n问题:")
    print(q)


    print("检索结果:")
    print(result)



print("\n========== 4. 测试 Formatter ==========")


result = retrieval.retrieve(
    "我的职业和兴趣是什么",
    all_memory
)


format_result = formatter.format(
    result
)


print(format_result)



print("\n========== 5. 测试 access_count ==========")


before = memory.get_memory()


print("增加前:")

print(
    before
)


memory.increase_access(
    [
        "job",
        "hobby"
    ]
)


after = memory.get_memory()


print("\n增加后:")

print(
    after
)



print("\n========== 6. 测试 Update ==========")


update_result = update.update(

    all_memory,

    {
        "job":"测试开发"
    }

)


print(update_result)



print("\n========== 测试结束 ==========")