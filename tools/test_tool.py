from tools.tool_base import Tool
from tools.tool_manager import ToolManager
from tools.calculator import add


# 创建工具

calculator = Tool(
    name="calculator",
    description="计算两个数字相加",
    func=add
)


# 创建工具管理器

manager = ToolManager()


# 注册工具

manager.register(
    calculator
)


# 调用工具

result = manager.run(
    "calculator",
    10,
    20
)


print("计算结果：")
print(result)