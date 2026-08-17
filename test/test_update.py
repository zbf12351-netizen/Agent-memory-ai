from memory.memory_update import MemoryUpdate


old_memory = {
    "job":"Python开发",
    "hobby":["跳舞"]
}


new_memory = {
    "job":"Java开发",
    "hobby":["篮球"]
}


update = MemoryUpdate()


result = update.update(
    old_memory,
    new_memory
)


print(result)