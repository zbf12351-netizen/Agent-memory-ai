from memory.memory_long import LongTermMemory


memory = LongTermMemory()


print("修改前:")
print(memory.get_memory())


memory.increase_access(
    [
        "job",
        "hobby"
    ]
)


print("修改后:")
print(memory.get_memory())