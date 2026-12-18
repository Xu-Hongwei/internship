
from time import sleep
from app.models.task import TaskRecord


# 创建任务
task = TaskRecord(task_name="search_papers")

print("初始状态：", task.status)
print("任务 ID：", task.task_id)

# 开始任务
task.start()

print("当前状态：", task.status)

# 模拟论文检索耗时
sleep(1)

# 任务成功
task.succeed()

print("最终状态：", task.status)
print("开始时间：", task.started_at)
print("结束时间：", task.finished_at)
print("执行耗时：", task.elapsed_seconds)
print("错误信息：", task.error_message)


print("\n========== 失败任务测试 ==========")

task = TaskRecord(task_name="search_papers")

task.start()

try:
    sleep(0.5)

    # 模拟网络请求超时
    raise TimeoutError("论文检索请求超时")

except TimeoutError as e:
    task.fail(str(e))

print("最终状态：", task.status)
print("执行耗时：", task.elapsed_seconds)
print("错误信息：", task.error_message)