import sys
import os
import json
import time
from datetime import datetime


# ============================================================
# 添加项目根目录
# ============================================================

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


from agent.agent import Agent


# ============================================================
# 测试报告目录
# ============================================================

REPORT_DIR = os.path.join(
    os.path.dirname(
        os.path.abspath(__file__)
    ),
    "reports"
)

os.makedirs(
    REPORT_DIR,
    exist_ok=True
)


REPORT_TIME = datetime.now().strftime(
    "%Y%m%d_%H%M%S"
)

REPORT_FILE = os.path.join(
    REPORT_DIR,
    f"test_v42_report_{REPORT_TIME}.txt"
)


# ============================================================
# 测试统计
# ============================================================

total = 0
passed = 0
failed = 0
skipped = 0


# ============================================================
# 打开报告
# ============================================================

report = open(
    REPORT_FILE,
    "w",
    encoding="utf-8"
)


# ============================================================
# 双输出
#
# 终端显示
# +
# 报告文件保存
# ============================================================

def log(text=""):

    text = str(text)

    print(
        text,
        flush=True
    )

    report.write(
        text + "\n"
    )

    report.flush()


# ============================================================
# 分隔线
# ============================================================

def line():

    log(
        "=" * 70
    )


# ============================================================
# 标题
# ============================================================

def title(text):

    log()
    line()
    log(text)
    line()
    log()


# ============================================================
# 测试开始
# ============================================================

def test_start(
    test_type,
    question
):

    global total

    total += 1

    log()
    log(
        "-" * 70
    )

    log(
        f"[测试 {total}] {test_type}"
    )

    log(
        f"问题：{question}"
    )

    log(
        "状态：RUNNING..."
    )

    log()


# ============================================================
# 测试结束
# ============================================================

def test_result(
    success,
    detail=""
):

    global passed
    global failed

    if success:

        passed += 1

        log(
            ">>> PASS"
        )

    else:

        failed += 1

        log(
            ">>> FAIL"
        )

    if detail:

        log(
            detail
        )


# ============================================================
# Router 测试
# ============================================================

def check_router(
    question,
    expected
):

    test_start(
        "Router测试",
        question
    )

    try:

        # ====================================================
        # 注意：
        #
        # 这里不再 redirect_stdout
        #
        # Agent 内部日志会实时显示在终端
        # ====================================================

        result = agent.route(
            question
        )

        actual = result.get(
            "route"
        )

        log()

        log(
            f"期望路由：{expected}"
        )

        log(
            f"实际路由：{actual}"
        )

        success = (
            actual == expected
        )

        test_result(
            success
        )

        return success

    except Exception as e:

        log()

        log(
            "测试异常："
        )

        log(
            str(e)
        )

        test_result(
            False
        )

        return False


# ============================================================
# Agent回答测试
# ============================================================

def check_answer(
    question,
    expected_keywords=None,
    unexpected_keywords=None
):

    test_start(
        "Agent回答测试",
        question
    )

    try:

        # ====================================================
        # 实时执行
        # ====================================================

        answer = agent.run(
            question
        )

        log()

        log(
            "最终AI回答："
        )

        log(
            answer
        )

        success = True

        # ====================================================
        # 必须包含
        # ====================================================

        if expected_keywords:

            log()

            log(
                "必须包含："
            )

            for keyword in expected_keywords:

                if keyword in answer:

                    log(
                        f"[PASS] 包含：{keyword}"
                    )

                else:

                    log(
                        f"[FAIL] 缺少：{keyword}"
                    )

                    success = False

        # ====================================================
        # 禁止出现
        # ====================================================

        if unexpected_keywords:

            log()

            log(
                "不能包含："
            )

            for keyword in unexpected_keywords:

                if keyword in answer:

                    log(
                        f"[FAIL] 出现：{keyword}"
                    )

                    success = False

                else:

                    log(
                        f"[PASS] 未出现：{keyword}"
                    )

        log()

        test_result(
            success
        )

        return success

    except Exception as e:

        log()

        log(
            "测试异常："
        )

        log(
            str(e)
        )

        test_result(
            False
        )

        return False


# ============================================================
# 创建 Agent
# ============================================================

print()

print(
    "=" * 60
)

print(
    "          Agent V4.2 自动化测试"
)

print(
    "=" * 60
)

print()

print(
    "[1/1] 正在初始化 Agent，请稍候..."
)

print(
    flush=True
)

try:

    start_time = time.time()

    agent = Agent()

    elapsed = time.time() - start_time

    print(
        f"[完成] Agent 初始化成功 "
        f"({elapsed:.2f} 秒)"
    )

except Exception as e:

    print()

    print(
        "=" * 60
    )

    print(
        "Agent 初始化失败"
    )

    print(
        "=" * 60
    )

    print(
        str(e)
    )

    report.close()

    raise


# ============================================================
# 报告头
# ============================================================

log(
    "Agent V4.2 自动化测试报告"
)

log(
    "=" * 70
)

log(
    f"测试时间："
    f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
)

log(
    f"测试程序：test_v42.py"
)

log()

log(
    "测试模式：实时输出 + 文件报告"
)

log()


# ============================================================
# 第一部分
# Router
# ============================================================

title(
    "第一部分：Router 测试"
)


check_router(
    "我会Redis吗",
    "memory"
)

check_router(
    "我会Python吗",
    "memory"
)

check_router(
    "我喜欢篮球吗",
    "memory"
)

check_router(
    "我喜欢足球吗",
    "memory"
)

check_router(
    "10加20是多少",
    "tool"
)

check_router(
    "100除以5是多少",
    "tool"
)

check_router(
    "我的年龄加20是多少",
    "memory_tool"
)

check_router(
    "我的年龄乘2是多少",
    "memory_tool"
)

check_router(
    "什么是Redis",
    "normal"
)

check_router(
    "Python是什么",
    "normal"
)


# ============================================================
# 第二部分
# 个人事实
# ============================================================

title(
    "第二部分：个人事实查询"
)


check_answer(
    "我会Spring Boot吗",
    expected_keywords=[
        "Spring Boot"
    ]
)

check_answer(
    "我会Redis吗",
    expected_keywords=[
        "Redis"
    ]
)

check_answer(
    "我会Docker吗",
    expected_keywords=[
        "Docker"
    ]
)

check_answer(
    "我会MySQL吗",
    expected_keywords=[
        "MySQL"
    ]
)

check_answer(
    "我会Python吗",
    expected_keywords=[
        "没有"
    ]
)

check_answer(
    "我会Go吗",
    expected_keywords=[
        "没有"
    ]
)

check_answer(
    "我会C++吗",
    expected_keywords=[
        "没有"
    ]
)

check_answer(
    "我喜欢篮球吗",
    expected_keywords=[
        "篮球"
    ]
)

check_answer(
    "我喜欢羽毛球吗",
    expected_keywords=[
        "羽毛球"
    ]
)

check_answer(
    "我喜欢乒乓球吗",
    expected_keywords=[
        "乒乓球"
    ]
)

check_answer(
    "我喜欢足球吗",
    expected_keywords=[
        "没有"
    ]
)


# ============================================================
# 第三部分
# 防止错误推断
# ============================================================

title(
    "第三部分：防止错误推断"
)


check_answer(
    "我喜欢足球吗",
    expected_keywords=[
        "没有"
    ],
    unexpected_keywords=[
        "你喜欢足球"
    ]
)

check_answer(
    "我喜欢网球吗",
    expected_keywords=[
        "没有"
    ],
    unexpected_keywords=[
        "你喜欢网球"
    ]
)

check_answer(
    "我会Python吗",
    expected_keywords=[
        "没有"
    ],
    unexpected_keywords=[
        "你会Python",
        "你掌握Python"
    ]
)

check_answer(
    "我会Kubernetes吗",
    expected_keywords=[
        "没有"
    ],
    unexpected_keywords=[
        "你会Kubernetes"
    ]
)


# ============================================================
# 第四部分
# 大小写与别名
# ============================================================

title(
    "第四部分：大小写与别名测试"
)


check_answer(
    "我会java吗"
)

check_answer(
    "我会redis吗",
    expected_keywords=[
        "Redis"
    ]
)

check_answer(
    "我会golang吗"
)

check_answer(
    "我会cpp吗"
)


# ============================================================
# 第五部分
# 综合个人信息
# ============================================================

title(
    "第五部分：个人信息综合查询"
)


check_answer(
    "我的技能有哪些"
)

check_answer(
    "我的爱好有哪些"
)

check_answer(
    "我的工作是什么"
)

check_answer(
    "我多少岁"
)

check_answer(
    "我住在哪里"
)

check_answer(
    "我的目标是什么"
)

check_answer(
    "我叫什么名字"
)


# ============================================================
# 第六部分
# 正向记忆
# ============================================================

ENABLE_MEMORY_WRITE_TEST = False


title(
    "第六部分：正向个人事实测试"
)


if ENABLE_MEMORY_WRITE_TEST:

    log(
        "状态：RUNNING"
    )

    check_answer(
        "我会Java"
    )

    check_answer(
        "我喜欢足球"
    )

else:

    global_skipped = 2

    skipped += global_skipped

    log(
        "状态：SKIPPED"
    )

    log(
        "原因：防止测试污染当前长期记忆"
    )

    log(
        f"跳过数量：{global_skipped}"
    )


# ============================================================
# 第七部分
# 否定事实保护
# ============================================================

title(
    "第七部分：否定事实保护"
)


check_router(
    "我不会Go",
    "normal"
)

check_router(
    "我不会C++",
    "normal"
)

check_router(
    "我不喜欢足球",
    "normal"
)

check_router(
    "我讨厌篮球",
    "normal"
)


# ============================================================
# 第八部分
# Calculator
# ============================================================

title(
    "第八部分：Calculator工具"
)


check_answer(
    "10加20是多少",
    expected_keywords=[
        "30"
    ]
)

check_answer(
    "100减30是多少",
    expected_keywords=[
        "70"
    ]
)

check_answer(
    "6乘7是多少",
    expected_keywords=[
        "42"
    ]
)

check_answer(
    "100除以4是多少",
    expected_keywords=[
        "25"
    ]
)


# ============================================================
# 第九部分
# memory_tool
# ============================================================

title(
    "第九部分：memory_tool"
)


check_router(
    "我的年龄加20是多少",
    "memory_tool"
)

check_router(
    "我的年龄乘2是多少",
    "memory_tool"
)

check_router(
    "我的年龄减5是多少",
    "memory_tool"
)

check_answer(
    "我的年龄加20是多少"
)

check_answer(
    "我的年龄乘2是多少"
)

check_answer(
    "我的年龄减5是多少"
)


# ============================================================
# 第十部分
# 边界
# ============================================================

title(
    "第十部分：边界测试"
)


check_answer(
    "我会Rust吗",
    expected_keywords=[
        "没有"
    ]
)

check_answer(
    "我喜欢游泳吗",
    expected_keywords=[
        "没有"
    ]
)

check_answer(
    "我住北京吗"
)

check_answer(
    "我的工作是Java开发吗"
)


# ============================================================
# 第十一部分
# 长期记忆完整性
# ============================================================

title(
    "第十一部分：长期记忆完整性"
)


try:

    memory = agent.long_memory.get_memory()

    log(
        "当前长期记忆："
    )

    log(
        json.dumps(
            memory,
            ensure_ascii=False,
            indent=4
        )
    )

    log()

    required_keys = [
        "name",
        "age",
        "job",
        "skill",
        "hobby",
        "goal",
        "city"
    ]

    for key in required_keys:

        if key in memory:

            log(
                f"[PASS] {key}"
            )

        else:

            log(
                f"[WARN] {key} 不存在"
            )

except Exception as e:

    log(
        "读取长期记忆失败："
    )

    log(
        str(e)
    )


# ============================================================
# 最终统计
# ============================================================

title(
    "最终测试统计"
)


rate = 0

if total > 0:

    rate = (
        passed /
        total *
        100
    )


log(
    f"总测试数：{total}"
)

log(
    f"通过：{passed}"
)

log(
    f"失败：{failed}"
)

log(
    f"跳过：{skipped}"
)

log(
    f"通过率：{rate:.2f}%"
)

log()


if failed == 0:

    log(
        "最终结果：PASS"
    )

    log(
        "所有自动检查均通过。"
    )

else:

    log(
        "最终结果：FAIL"
    )

    log(
        "存在失败测试，请查看详细日志。"
    )


log()

log(
    "=" * 70
)

log(
    "测试报告结束"
)

log(
    "=" * 70
)


# ============================================================
# 关闭报告
# ============================================================

report.close()


# ============================================================
# 终端最终摘要
# ============================================================

print()

print(
    "=" * 60
)

print(
    "          Agent V4.2 测试完成"
)

print(
    "=" * 60
)

print()

print(
    f"总测试数：{total}"
)

print(
    f"通过：{passed}"
)

print(
    f"失败：{failed}"
)

print(
    f"跳过：{skipped}"
)

print(
    f"通过率：{rate:.2f}%"
)

print()

if failed == 0:

    print(
        ">>> 测试结果：PASS"
    )

else:

    print(
        ">>> 测试结果：FAIL"
    )

print()

print(
    "详细测试报告："
)

print(
    os.path.abspath(
        REPORT_FILE
    )
)

print()

print(
    "=" * 60
)